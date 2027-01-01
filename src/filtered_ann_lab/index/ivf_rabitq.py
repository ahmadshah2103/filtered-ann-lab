"""Bitmap-pruned IVF with RaBitQ cluster scans and optional SOAR spilling."""

from __future__ import annotations

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import SearchStats
from filtered_ann_lab.index.kmeans import (
    default_ivf_k,
    kmeans,
    soar_secondary_assignment,
)
from filtered_ann_lab.index.quant import merge_topk
from filtered_ann_lab.index.rabitq import RaBitQCodec
from filtered_ann_lab.workloads.predicates import (
    Predicate,
    PredicateIndex,
    bitmap_to_ids,
    roaring_nbytes,
)


class BitmapPrunedIVFRaBitQ:
    """Non-HNSW filtered IVF: O(1) empty-cluster skip + RaBitQ + exact cutover."""

    def __init__(
        self,
        vectors: np.ndarray,
        *,
        k_clusters: int | None = None,
        seed: int = 0,
        n_iter: int = 8,
        use_soar: bool = False,
        soar_lambda: float = 1.0,
        rerank_k: int = 4000,
        dense_threshold: float = 0.15,
        work_budget_alpha: float = 1.0,
        exact_scan_threshold: int = 2048,
        nprobe_cap: int | None = None,
        name: str | None = None,
        centroids: np.ndarray | None = None,
        primary: np.ndarray | None = None,
    ) -> None:
        self.vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        self.n, self.dim = self.vectors.shape
        self.k_clusters = int(k_clusters if k_clusters is not None else default_ivf_k(self.n))
        self.k_clusters = int(min(max(self.k_clusters, 1), self.n))
        self.use_soar = bool(use_soar)
        self.soar_lambda = float(soar_lambda)
        self.rerank_k = int(rerank_k)
        self.dense_threshold = float(dense_threshold)
        self.work_budget_alpha = float(work_budget_alpha)
        self.exact_scan_threshold = int(exact_scan_threshold)
        self.nprobe_cap = int(nprobe_cap) if nprobe_cap is not None else self.k_clusters
        self.name = name or (
            "SOAR-BitmapIVF-RaBitQ" if self.use_soar else "BitmapPrunedIVF-RaBitQ"
        )
        self.exact = ExactSIMD(self.vectors)
        self.codec = RaBitQCodec(self.dim, seed=seed + 17)

        if centroids is not None and primary is not None:
            self.centroids = np.ascontiguousarray(centroids, dtype=np.float32)
            self.primary = np.ascontiguousarray(primary, dtype=np.int32)
            self.k_clusters = int(self.centroids.shape[0])
        else:
            self.centroids, self.primary = kmeans(
                self.vectors, self.k_clusters, n_iter=n_iter, seed=seed
            )
        self.centroid_norms = np.einsum("ij,ij->i", self.centroids, self.centroids)
        self.secondary = (
            soar_secondary_assignment(
                self.vectors, self.centroids, self.primary, lam=self.soar_lambda
            )
            if self.use_soar
            else None
        )

        self.primary_members, self.primary_bitmaps = self._build_lists(self.primary)
        if self.use_soar and self.secondary is not None:
            self.secondary_members, self.secondary_bitmaps = self._build_lists(self.secondary)
        else:
            self.secondary_members = None
            self.secondary_bitmaps = None

        self.primary_codes, self.primary_norms, self.primary_ip = self.codec.encode(
            self.vectors, self.centroids, self.primary
        )
        if self.use_soar and self.secondary is not None:
            self.secondary_codes, self.secondary_norms, self.secondary_ip = self.codec.encode(
                self.vectors, self.centroids, self.secondary
            )
        else:
            self.secondary_codes = None
            self.secondary_norms = None
            self.secondary_ip = None

        self.predicate_index: PredicateIndex | None = None
        self._match_ids = np.empty(0, dtype=np.int32)
        self._match_mask = np.zeros(self.n, dtype=np.uint8)
        self._match_bitmap: BitMap | None = None
        self._mask_workspace = np.zeros(self.n, dtype=np.uint8)
        self.last_nprobe_eff = 0
        self.last_empty_skips = 0
        self.last_cutover = "ivf_completed"
        self.last_duplicate_skips = 0
        self.nprobe_eff_sum = 0
        self.nprobe_queries = 0

    def _build_lists(self, assignment: np.ndarray) -> tuple[list[np.ndarray], list[BitMap]]:
        members: list[np.ndarray] = []
        bitmaps: list[BitMap] = []
        for cluster in range(self.k_clusters):
            ids = np.flatnonzero(assignment == cluster).astype(np.int32)
            members.append(ids)
            bitmaps.append(BitMap(ids.tolist()) if ids.size else BitMap())
        return members, bitmaps

    def index_nbytes(self) -> int:
        total = int(
            self.vectors.nbytes
            + self.centroids.nbytes
            + self.centroid_norms.nbytes
            + self.primary.nbytes
            + self.primary_codes.nbytes
            + self.primary_norms.nbytes
            + self.primary_ip.nbytes
            + self.codec.nbytes_rotation()
        )
        for ids, bitmap in zip(self.primary_members, self.primary_bitmaps, strict=True):
            total += int(ids.nbytes) + roaring_nbytes(bitmap)
        if self.use_soar and self.secondary is not None:
            total += int(self.secondary.nbytes)
            total += int(self.secondary_codes.nbytes + self.secondary_norms.nbytes + self.secondary_ip.nbytes)
            for ids, bitmap in zip(self.secondary_members, self.secondary_bitmaps, strict=True):
                total += int(ids.nbytes) + roaring_nbytes(bitmap)
        if self.predicate_index is not None:
            total += self.predicate_index.nbytes()
        return total

    def ram_ratio_vs_graph(self, graph_bytes: int) -> float:
        return self.index_nbytes() / max(int(graph_bytes), 1)

    def ram_ratio_vs_graph_and_vectors(self, graph_bytes: int) -> float:
        base = max(int(graph_bytes) + int(self.vectors.nbytes), 1)
        return self.index_nbytes() / base

    def install_predicate_index(self, predicate_index: PredicateIndex) -> None:
        self.predicate_index = predicate_index

    def bind_matches(self, matching_ids: np.ndarray, matching_bitmap: BitMap | None = None) -> None:
        ids = np.asarray(matching_ids, dtype=np.int32)
        mask = self._mask_workspace
        mask.fill(0)
        if ids.size:
            mask[ids] = 1
        self._match_ids = ids
        self._match_mask = mask
        if matching_bitmap is not None:
            self._match_bitmap = matching_bitmap
        elif ids.size:
            self._match_bitmap = BitMap(ids.astype(np.uint32).tolist())
        else:
            self._match_bitmap = BitMap()

    def evaluate_predicate(self, predicate: Predicate) -> np.ndarray:
        if self.predicate_index is None:
            raise RuntimeError("install_predicate_index() before evaluating predicates")
        bitmap = self.predicate_index.evaluate(predicate)
        ids = bitmap_to_ids(bitmap)
        self.bind_matches(ids, bitmap)
        return ids

    def work_budget(self, n_match: int) -> int:
        return max(1, int(self.work_budget_alpha * n_match))

    def centroid_distances(self, query: np.ndarray) -> np.ndarray:
        q = np.asarray(query, dtype=np.float32)
        q_norm = float(np.dot(q, q))
        dist = self.centroid_norms + q_norm - 2.0 * (self.centroids @ q)
        return np.maximum(dist, 0.0)

    def _cluster_intersection(
        self, cluster: int, bitmap: BitMap, *, secondary: bool = False
    ) -> int:
        tables = self.secondary_bitmaps if secondary else self.primary_bitmaps
        return int(tables[int(cluster)].intersection_cardinality(bitmap))

    def _passing_ids(self, cluster: int, bitmap: BitMap, *, secondary: bool = False) -> np.ndarray:
        tables = self.secondary_bitmaps if secondary else self.primary_bitmaps
        return bitmap_to_ids(tables[int(cluster)].intersection(bitmap))

    def _scan_cluster(
        self,
        query: np.ndarray,
        cluster: int,
        bitmap: BitMap,
        mask: np.ndarray,
        *,
        secondary: bool = False,
    ) -> tuple[np.ndarray, np.ndarray, int]:
        members = (
            self.secondary_members[cluster] if secondary else self.primary_members[cluster]
        )
        n_members = int(members.size)
        if n_members == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), 0
        card = self._cluster_intersection(cluster, bitmap, secondary=secondary)
        if card == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), 0
        density = card / float(n_members)
        if density < self.dense_threshold:
            ids = self._passing_ids(cluster, bitmap, secondary=secondary)
        else:
            # Dense: walk the contiguous cluster block and keep mask hits.
            ids = members[mask[members] != 0]
        if ids.size == 0:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), 0
        codes = self.secondary_codes if secondary else self.primary_codes
        norms = self.secondary_norms if secondary else self.primary_norms
        ip_obar = self.secondary_ip if secondary else self.primary_ip
        scores = self.codec.estimate_l2(
            query,
            self.centroids[cluster],
            ids,
            codes,
            norms,
            ip_obar,
            cluster=cluster,
            query_rot=getattr(self, "_query_rot", None),
        )
        return ids.astype(np.int32, copy=False), scores, int(ids.size)

    def search(
        self,
        query: np.ndarray,
        k: int = 10,
        predicate: Predicate | None = None,
        matching_ids: np.ndarray | None = None,
        matching_bitmap: BitMap | None = None,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        if predicate is not None:
            self.evaluate_predicate(predicate)
        elif matching_ids is not None:
            self.bind_matches(matching_ids, matching_bitmap)

        ids = self._match_ids
        mask = self._match_mask
        n_match = int(ids.shape[0])
        self.last_nprobe_eff = 0
        self.last_empty_skips = 0
        self.last_duplicate_skips = 0
        stats = SearchStats()

        if n_match == 0:
            self.last_cutover = "exact_floor"
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.float64), stats

        if n_match <= self.exact_scan_threshold:
            out_ids, out_d, stats = self.exact.search(query, ids, k=k)
            self.last_cutover = "exact_floor"
            return out_ids, out_d, stats

        bitmap = self._match_bitmap if self._match_bitmap is not None else BitMap()
        self._query_rot = self.codec.rotate_query(np.asarray(query, dtype=np.float32)).copy()
        dist = self.centroid_distances(query)
        order = np.argsort(dist, kind="mergesort")
        budget = self.work_budget(n_match)
        work = int(self.k_clusters)
        cand_ids: list[np.ndarray] = []
        cand_scores: list[np.ndarray] = []
        seen = np.zeros(self.n, dtype=np.uint8)
        nprobe_eff = 0
        empty_skips = 0
        dup_skips = 0
        target = min(max(self.rerank_k, 8 * k), n_match)

        for cluster in order.tolist():
            if nprobe_eff >= self.nprobe_cap:
                break
            primary_card = self._cluster_intersection(cluster, bitmap, secondary=False)
            secondary_card = 0
            if self.use_soar:
                secondary_card = self._cluster_intersection(cluster, bitmap, secondary=True)
            if primary_card == 0 and secondary_card == 0:
                empty_skips += 1
                continue

            nprobe_eff += 1
            scored_here = 0
            for secondary, card in ((False, primary_card), (True, secondary_card)):
                if secondary and not self.use_soar:
                    continue
                if card == 0:
                    continue
                hit_ids, hit_scores, n_scored = self._scan_cluster(
                    query, cluster, bitmap, mask, secondary=secondary
                )
                if hit_ids.size == 0:
                    continue
                fresh = seen[hit_ids] == 0
                dup_skips += int(np.count_nonzero(~fresh))
                hit_ids = hit_ids[fresh]
                hit_scores = hit_scores[fresh]
                if hit_ids.size:
                    seen[hit_ids] = 1
                    cand_ids.append(hit_ids)
                    cand_scores.append(hit_scores)
                    scored_here += int(hit_ids.size)
            work += scored_here
            n_cand = int(sum(int(c.size) for c in cand_ids))
            if work >= budget and n_cand < min(k, n_match):
                out_ids, out_d, stats = self.exact.search(query, ids, k=k)
                self.last_cutover = "budget_cutover"
                self.last_nprobe_eff = nprobe_eff
                self.last_empty_skips = empty_skips
                self.last_duplicate_skips = dup_skips
                self.nprobe_eff_sum += nprobe_eff
                self.nprobe_queries += 1
                return out_ids, out_d, stats
            if n_cand >= target:
                break
            if work >= budget:
                break

        self.last_nprobe_eff = nprobe_eff
        self.last_empty_skips = empty_skips
        self.last_duplicate_skips = dup_skips
        self.nprobe_eff_sum += nprobe_eff
        self.nprobe_queries += 1

        if not cand_ids:
            out_ids, out_d, stats = self.exact.search(query, ids, k=k)
            self.last_cutover = "budget_cutover"
            return out_ids, out_d, stats

        all_ids = np.concatenate(cand_ids)
        all_scores = np.concatenate(cand_scores)
        # If the RaBitQ pool is only modestly larger than the rerank budget,
        # exact-score every candidate so a near-miss at the 4k boundary cannot
        # drop a true neighbor.
        pool = int(all_ids.size)
        if pool <= max(2 * self.rerank_k, 8000):
            rerank_ids = all_ids
        else:
            take = min(max(self.rerank_k, k), pool)
            part = np.argpartition(all_scores, take - 1)[:take]
            rerank_ids = all_ids[part]
        out_ids, out_d, rerank_stats = self.exact.search(query, rerank_ids, k=k)
        stats = SearchStats(dist_evals=work + int(rerank_stats.dist_evals), hops=0)

        if out_ids.size < min(k, n_match):
            exact_ids, exact_d, exact_stats = self.exact.search(query, ids, k=k)
            self.last_cutover = "budget_cutover"
            stats = SearchStats(
                dist_evals=int(stats.dist_evals) + int(exact_stats.dist_evals), hops=0
            )
            return exact_ids, exact_d, stats

        # If the quantized pool is thin relative to |A| and work already blew the
        # budget, fall back to exact SIMD rather than returning a short list.
        if work >= budget and pool < min(self.rerank_k, n_match) and n_match <= budget:
            exact_ids, exact_d, exact_stats = self.exact.search(query, ids, k=k)
            merged_ids, merged_d = merge_topk(out_ids, out_d, exact_ids, exact_d, k)
            self.last_cutover = "budget_cutover"
            stats = SearchStats(
                dist_evals=int(stats.dist_evals) + int(exact_stats.dist_evals), hops=0
            )
            return merged_ids, merged_d, stats

        self.last_cutover = "ivf_completed"
        return out_ids, out_d, stats

    def mean_nprobe_eff(self) -> float:
        if self.nprobe_queries == 0:
            return 0.0
        return self.nprobe_eff_sum / float(self.nprobe_queries)

    def reset_probe_stats(self) -> None:
        self.nprobe_eff_sum = 0
        self.nprobe_queries = 0


def make_ivf_method(vectors: np.ndarray, **kwargs) -> BitmapPrunedIVFRaBitQ:
    kwargs.setdefault("use_soar", False)
    kwargs.setdefault("name", "BitmapPrunedIVF-RaBitQ")
    return BitmapPrunedIVFRaBitQ(vectors, **kwargs)


def make_soar_ivf_method(vectors: np.ndarray, **kwargs) -> BitmapPrunedIVFRaBitQ:
    kwargs.setdefault("use_soar", True)
    kwargs.setdefault("name", "SOAR-BitmapIVF-RaBitQ")
    return BitmapPrunedIVFRaBitQ(vectors, **kwargs)


__all__ = [
    "BitmapPrunedIVFRaBitQ",
    "make_ivf_method",
    "make_soar_ivf_method",
]
