"""EpochBridgeHNSW: epoch-locked Roaring grants, SIMD floor, SPRT cutover, bridges."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import MODE_BITSET, MODE_SEEDED, empty_bridge_tables
from filtered_ann_lab.index.sprt import sprt_config_for_selectivity


def roaring_nbytes(bitmap: BitMap) -> int:
    stats = bitmap.get_statistics()
    return int(
        stats["n_bytes_array_containers"]
        + stats["n_bytes_run_containers"]
        + stats["n_bytes_bitset_containers"]
        + 32
    )


def bitmap_to_ids(bitmap: BitMap) -> np.ndarray:
    if len(bitmap) == 0:
        return np.empty(0, dtype=np.int32)
    return np.fromiter(bitmap, dtype=np.int32, count=len(bitmap))


def mask_from_ids(n: int, ids: np.ndarray) -> np.ndarray:
    mask = np.zeros(n, dtype=np.uint8)
    if ids.size:
        mask[ids] = 1
    return mask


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


class EpochBridgeHNSW:
    """Constructive filtered ANN hybrid on top of a shared HNSW graph."""

    def __init__(
        self,
        index: HNSWIndex,
        *,
        use_bridges: bool = False,
        ef_search: int = 64,
        exact_scan_threshold: int = 2048,
        n_seeds: int = 8,
        sprt_window: int = 48,
        m_bridge: int = 6,
        hub_level_hint: str = "team",
    ) -> None:
        self.index = index
        self.use_bridges = use_bridges
        self.ef_search = ef_search
        self.exact_scan_threshold = exact_scan_threshold
        self.n_seeds = n_seeds
        self.sprt_window = sprt_window
        self.m_bridge = m_bridge
        self.hub_level_hint = hub_level_hint
        self.exact = ExactSIMD(index.vectors)
        self.name = "EpochBridgeHNSW+Bridges" if use_bridges else "EpochBridgeHNSW"
        self.epoch = 0
        self._root_bitmaps: dict[str, BitMap] = {}
        self._active_roots: tuple[str, ...] = ()
        self._auth_bitmap = BitMap()
        self._auth_ids = np.empty(0, dtype=np.int32)
        self._auth_mask = np.zeros(index.n, dtype=np.uint8)
        self.cutover = CutoverStats()
        self.last_cutover = "graph_completed"
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(index.n, m_bridge)
        self.hub_ids = np.empty(0, dtype=np.int32)
        self._path_of: np.ndarray | None = None
        self._bridges_built = False
        self._installed_token: int | None = None

    def index_nbytes(self) -> int:
        total = self.index.graph_nbytes()
        for bm in self._root_bitmaps.values():
            total += roaring_nbytes(bm)
        total += roaring_nbytes(self._auth_bitmap)
        if self.use_bridges:
            total += int(self.bridge_neigh.nbytes + self.bridge_deg.nbytes + self.hub_ids.nbytes)
        return total

    def ram_overhead_ratio(self) -> float:
        base = max(self.index.graph_nbytes(), 1)
        return self.index_nbytes() / base

    def install_hierarchy(self, path_of: np.ndarray, node_members: dict[str, np.ndarray]) -> None:
        """Build one Roaring bitmap per hierarchy node / grant root."""
        token = id(node_members)
        if self._installed_token == token and self._root_bitmaps:
            return
        self._path_of = np.asarray(path_of)
        self._root_bitmaps = {}
        for root, members in node_members.items():
            self._root_bitmaps[root] = BitMap(np.asarray(members, dtype=np.uint32).tolist())
        self._installed_token = token
        if self.use_bridges and not self._bridges_built:
            self._build_bridges(node_members)
            if self.hub_ids.size == 0:
                self._build_geometric_hubs()
            self._bridges_built = True

    def install_flat_bitmap(self, authorized_ids: np.ndarray, key: str = "flat") -> None:
        """Install a single grant root for non-hierarchical filter workloads."""
        ids = np.asarray(authorized_ids, dtype=np.int32)
        members = {key: ids}
        # Flat grants change every query; keep previously built geometric bridges.
        self._installed_token = None
        self.install_hierarchy(path_of=np.zeros(self.index.n, dtype=np.int32), node_members=members)
        self.grant([key])

    def _build_bridges(self, node_members: dict[str, np.ndarray]) -> None:
        """Sparse medoid hubs per subtree, linked to nearby hubs."""
        vectors = self.index.vectors
        hubs: list[int] = []
        # Prefer mid-level subtrees so the overlay stays sparse.
        ranked = sorted(node_members.items(), key=lambda kv: (kv[0].count("."), -len(kv[1])))
        for root, members in ranked:
            depth = root.count(".")
            if depth < 1 or depth > 3:
                continue
            mem = np.asarray(members, dtype=np.int32)
            if mem.size < 4:
                continue
            centroid = vectors[mem].mean(axis=0)
            diff = vectors[mem] - centroid
            medoid = int(mem[int(np.argmin(np.einsum("ij,ij->i", diff, diff)))])
            hubs.append(medoid)
        if not hubs:
            self.hub_ids = np.empty(0, dtype=np.int32)
            return
        hub_ids = np.unique(np.asarray(hubs, dtype=np.int32))
        self.hub_ids = hub_ids
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(self.index.n, self.m_bridge)
        hub_vecs = vectors[hub_ids]
        # Pairwise hub distances, connect each hub to m_bridge nearest other hubs.
        dots = hub_vecs @ hub_vecs.T
        # unit vectors: closer <=> larger dot; still use L2 for consistency
        sq = np.sum(hub_vecs * hub_vecs, axis=1, keepdims=True)
        d2 = sq + sq.T - 2.0 * dots
        np.fill_diagonal(d2, np.inf)
        k = min(self.m_bridge, max(hub_ids.size - 1, 0))
        if k <= 0:
            return
        nn = np.argpartition(d2, kth=k - 1, axis=1)[:, :k]
        for i, hid in enumerate(hub_ids):
            nbrs = hub_ids[nn[i]]
            self.bridge_deg[hid] = k
            self.bridge_neigh[hid, :k] = nbrs
            # Also attach hub shortcuts onto HNSW neighbors of the hub so the
            # beam can enter the overlay without landing exactly on the medoid.
            deg = int(self.index.deg0[hid])
            for t in range(min(deg, 4)):
                nb = int(self.index.neigh0[hid, t])
                if nb < 0:
                    continue
                if self.bridge_deg[nb] == 0:
                    self.bridge_deg[nb] = 1
                    self.bridge_neigh[nb, 0] = hid

    def _build_geometric_hubs(self, n_hubs: int = 64) -> None:
        """Fallback overlay: k-means-style medoids when the grant graph is flat."""
        n = self.index.n
        if n < 8:
            return
        rng = np.random.default_rng(0)
        hub_ids = np.unique(rng.choice(n, size=min(n_hubs, n), replace=False).astype(np.int32))
        # One Lloyd step against the sampled hubs, then snap to nearest vectors.
        vectors = self.index.vectors
        # Assign a subsample for speed on large N.
        sample_n = min(n, 4096)
        sample_idx = rng.choice(n, size=sample_n, replace=False)
        sample = vectors[sample_idx]
        hubs = vectors[hub_ids]
        # distances sample x hubs
        d2 = (
            np.sum(sample * sample, axis=1, keepdims=True)
            + np.sum(hubs * hubs, axis=1)
            - 2.0 * (sample @ hubs.T)
        )
        assign = np.argmin(d2, axis=1)
        snapped = []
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
        self.bridge_neigh, self.bridge_deg = empty_bridge_tables(self.index.n, self.m_bridge)
        if hub_ids.size <= 1:
            return
        hub_vecs = vectors[hub_ids]
        sq = np.sum(hub_vecs * hub_vecs, axis=1, keepdims=True)
        dist = sq + sq.T - 2.0 * (hub_vecs @ hub_vecs.T)
        np.fill_diagonal(dist, np.inf)
        k = min(self.m_bridge, hub_ids.size - 1)
        nn = np.argpartition(dist, kth=k - 1, axis=1)[:, :k]
        for i, hid in enumerate(hub_ids):
            self.bridge_deg[hid] = k
            self.bridge_neigh[hid, :k] = hub_ids[nn[i]]

    def grant(self, roots: list[str] | tuple[str, ...]) -> BitMap:
        """Union granted roots and publish a new authorized bitmap."""
        acc = BitMap()
        active = []
        for root in roots:
            bm = self._root_bitmaps.get(root)
            if bm is None:
                continue
            acc = acc.union(bm)
            active.append(root)
        self._publish(tuple(active), acc)
        return acc

    def revoke(self, roots: list[str] | tuple[str, ...]) -> BitMap:
        """Drop grant roots, atomically swap the bitmap, and bump the epoch."""
        remaining = [r for r in self._active_roots if r not in set(roots)]
        acc = BitMap()
        for root in remaining:
            bm = self._root_bitmaps.get(root)
            if bm is not None:
                acc = acc.union(bm)
        self._publish(tuple(remaining), acc)
        return acc

    def _publish(self, roots: tuple[str, ...], bitmap: BitMap) -> None:
        ids = bitmap_to_ids(bitmap)
        mask = mask_from_ids(self.index.n, ids)
        # Pointer swaps are atomic under the CPython GIL; epoch bump follows.
        self._active_roots = roots
        self._auth_bitmap = bitmap
        self._auth_ids = ids
        self._auth_mask = mask
        self.epoch += 1

    def authorized_ids(self) -> np.ndarray:
        return self._auth_ids

    def authorized_mask(self) -> np.ndarray:
        return self._auth_mask

    def _seeds_from_authorized(self, query: np.ndarray) -> np.ndarray:
        ids = self._auth_ids
        if ids.size == 0:
            return np.empty(0, dtype=np.int32)
        take = min(self.n_seeds * 4, ids.size)
        if ids.size <= take:
            sample = ids
        else:
            # Deterministic stride sample, then keep the closest seeds.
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
        selectivity_hint: float | None = None,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        epoch0 = self.epoch
        ids = self._auth_ids
        mask = self._auth_mask
        n_auth = int(ids.shape[0])
        stats = SearchStats()

        if n_auth == 0:
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            empty_i = np.empty(0, dtype=np.int32)
            empty_d = np.empty(0, dtype=np.float64)
            return empty_i, empty_d, stats

        # 1) Cardinality-aware exact SIMD floor.
        if n_auth <= self.exact_scan_threshold:
            out_ids, out_d, stats = self.exact.search(query, ids, k=k)
            self.last_cutover = "exact_floor"
            self.cutover.record("exact_floor")
            return self._reverify(query, k, epoch0, out_ids, out_d, stats)

        sel = selectivity_hint if selectivity_hint is not None else (n_auth / max(self.index.n, 1))
        cfg = sprt_config_for_selectivity(sel, window=self.sprt_window)

        # Probe local pass rate from the query neighborhood (global HNSW entry).
        # Authorized multi-seeding would otherwise start inside distant islands
        # and hide an anti-correlated desert around the query.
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
        # Complementary desert check: authorization rate among unfiltered nearest
        # neighbors of the query. Anti-correlated filters empty this neighborhood.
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
            return self._reverify(query, k, epoch0, out_ids, out_d, stats)

        seeds = self._seeds_from_authorized(query)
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
        if stats.sprt_abort:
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
            # If the graph returned fewer than k authorized hits, finish exactly.
            if out_ids.size < min(k, n_auth):
                out_ids, out_d, exact_stats = self.exact.search(query, ids, k=k)
                stats = SearchStats(
                    dist_evals=stats.dist_evals + exact_stats.dist_evals,
                    hops=stats.hops,
                    sprt_abort=False,
                    sprt_passes=stats.sprt_passes,
                    sprt_obs=stats.sprt_obs,
                )
                self.last_cutover = "sprt_cutover"
                self.cutover.record("sprt_cutover")
            else:
                self.last_cutover = "graph_completed"
                self.cutover.record("graph_completed")
        return self._reverify(query, k, epoch0, out_ids, out_d, stats)

    def _reverify(
        self,
        query: np.ndarray,
        k: int,
        epoch0: int,
        ids: np.ndarray,
        dists: np.ndarray,
        stats: SearchStats,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        """Re-check epoch and drop any ID that is unauthorized at return time."""
        if self.epoch != epoch0:
            # Grants changed while we searched: recompute against the live epoch.
            return self.search(query, k=k)
        live = self._auth_bitmap
        if ids.size == 0:
            return ids, dists, stats
        keep = np.fromiter((int(i) in live for i in ids), dtype=bool, count=ids.size)
        if bool(np.all(keep)):
            return ids, dists, stats
        ids_k = ids[keep]
        dists_k = dists[keep]
        return ids_k, dists_k, stats

    def unauthorized_fraction(self, ids: np.ndarray) -> float:
        if ids.size == 0:
            return 0.0
        live = self._auth_bitmap
        bad = sum(1 for i in ids if int(i) not in live)
        return bad / float(ids.size)


# Re-export for tests that inspect SPRT independently of the graph.
__all__ = [
    "CutoverStats",
    "EpochBridgeHNSW",
    "bitmap_to_ids",
    "roaring_nbytes",
]
