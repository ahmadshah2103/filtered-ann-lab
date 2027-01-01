"""AtlasAdaptiveHNSW+QuantCutover: v2 zero-tax path with lazy Anchor-Atlas teleport."""

from __future__ import annotations

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.index.atlas import AnchorAtlas
from filtered_ann_lab.index.cost_bounded import CostBoundedAdaptiveHNSW, CutoverStats
from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import MODE_BITSET, MODE_RACORN
from filtered_ann_lab.index.quant import merge_topk
from filtered_ann_lab.index.sprt import sprt_config_for_selectivity
from filtered_ann_lab.index.triggers import (
    NAIVE_RATE_THRESHOLD,
    NAIVE_WINDOW,
    TRIGGER_POLICIES,
    atlas_cutover_enabled,
    budget_enabled,
    detector_enabled,
    trigger_mode_for_policy,
)
from filtered_ann_lab.workloads.predicates import Predicate


class AtlasAdaptiveHNSW(CostBoundedAdaptiveHNSW):
    """v4 hybrid: start on the v2 HNSW path; teleport only after Wald-SPRT collapse.

    Easy / uncorrelated queries never touch the atlas. When SPRT fires, one
    vectorized centroid matmul ranks clusters, empty ``B_i ∩ A`` pockets skip in
    O(1), and layer-0 is reseeded from the nearest non-empty clusters. The 1-bit
    QuantCutover sidecar remains the hard-budget backstop over ``A \\ visited``.
    """

    def __init__(
        self,
        index: HNSWIndex,
        *,
        atlas: AnchorAtlas | None = None,
        atlas_k: int | None = None,
        atlas_seed: int = 0,
        teleport_clusters: int = 8,
        teleport_per_cluster: int = 4,
        teleport_max_seeds: int = 16,
        trigger_policy: str = "WaldSPRT",
        naive_window: int = NAIVE_WINDOW,
        naive_threshold: float = NAIVE_RATE_THRESHOLD,
        **kwargs,
    ) -> None:
        if trigger_policy not in TRIGGER_POLICIES:
            raise ValueError(f"unknown trigger policy {trigger_policy}")
        kwargs.setdefault("use_teleport", False)
        kwargs.setdefault("use_quant_cutover", trigger_policy != "UpfrontOnly")
        kwargs.setdefault("calibrate_budget", trigger_policy != "UpfrontOnly")
        kwargs.setdefault("use_ema", False)
        kwargs.setdefault("name", "AtlasAdaptiveHNSW+QuantCutover")
        super().__init__(index, **kwargs)
        self.trigger_policy = trigger_policy
        self.naive_window = int(naive_window)
        self.naive_threshold = float(naive_threshold)
        self.atlas = atlas if atlas is not None else AnchorAtlas(
            index.vectors, k=atlas_k, seed=atlas_seed
        )
        self.teleport_clusters = int(teleport_clusters)
        self.teleport_per_cluster = int(teleport_per_cluster)
        self.teleport_max_seeds = int(teleport_max_seeds)
        self.last_atlas_triggered = False
        self.last_atlas_empty_skips = 0
        self.last_atlas_probes = 0
        self.last_first_pass_sprt_abort = False
        self.last_trigger_fired = False
        self.last_trigger_hops = 0
        self.last_trigger_dist_evals = 0
        self.last_midsearch_cutover = False
        self.atlas_trigger_count = 0
        self.cutover = CutoverStats()

    def index_nbytes(self) -> int:
        return super().index_nbytes() + self.atlas.nbytes()

    def bind_matches(self, matching_ids: np.ndarray, matching_bitmap: BitMap | None = None) -> None:
        super().bind_matches(matching_ids)
        if matching_bitmap is not None:
            self._match_bitmap = matching_bitmap
        elif matching_ids.size:
            self._match_bitmap = BitMap(np.asarray(matching_ids, dtype=np.uint32).tolist())
        else:
            self._match_bitmap = BitMap()

    def evaluate_predicate(self, predicate: Predicate) -> np.ndarray:
        ids = super().evaluate_predicate(predicate)
        return ids

    def _ensure_bitmap(self) -> BitMap:
        if self._match_bitmap is None:
            ids = self._match_ids
            self._match_bitmap = (
                BitMap(np.asarray(ids, dtype=np.uint32).tolist()) if ids.size else BitMap()
            )
        return self._match_bitmap

    def _graph_search(
        self,
        query: np.ndarray,
        mask: np.ndarray,
        *,
        k: int,
        mode: int,
        budget: int,
        cfg,
        seeds: np.ndarray | None,
        sprt_enable: bool,
    ) -> tuple[np.ndarray, np.ndarray, SearchStats]:
        return self.index.search_filtered(
            query,
            mask,
            ef=max(self.ef_search, k),
            mode=mode,
            k=None,
            acorn_twohop_cap=self.twohop_cap,
            seeds=seeds,
            sprt_enable=sprt_enable,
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
            trigger_mode=trigger_mode_for_policy(self.trigger_policy),
            naive_w=self.naive_window,
            naive_thresh=self.naive_threshold,
        )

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
        self.last_atlas_triggered = False
        self.last_atlas_empty_skips = 0
        self.last_atlas_probes = 0
        self.last_first_pass_sprt_abort = False
        self.last_trigger_fired = False
        self.last_trigger_hops = 0
        self.last_trigger_dist_evals = 0
        self.last_midsearch_cutover = False
        self.atlas.reset_query_stats()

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
        use_budget = budget_enabled(self.trigger_policy)
        use_detector = detector_enabled(self.trigger_policy)
        use_cutover = atlas_cutover_enabled(self.trigger_policy)
        budget = self.work_budget(n_match) if use_budget else 0
        cfg = sprt_config_for_selectivity(sel, window=self.sprt_window)
        high_s = sel >= self.high_selectivity
        mode = MODE_BITSET if high_s else MODE_RACORN

        # v2 zero-tax path: no eager stride teleport, no atlas work.
        out_ids, out_d, stats = self._graph_search(
            query,
            mask,
            k=k,
            mode=mode,
            budget=budget,
            cfg=cfg,
            seeds=None,
            sprt_enable=use_detector,
        )
        self.last_graph_dist_evals = int(stats.dist_evals)
        self.last_first_pass_sprt_abort = bool(stats.sprt_abort)
        if stats.sprt_abort or stats.budget_abort:
            self.last_trigger_fired = bool(stats.sprt_abort)
            self.last_trigger_hops = int(stats.hops)
            self.last_trigger_dist_evals = int(stats.dist_evals)
            self.last_midsearch_cutover = True

        atlas_evals = 0
        if stats.sprt_abort and use_cutover:
            bitmap = self._ensure_bitmap()
            seeds = self.atlas.teleport_seeds(
                query,
                bitmap,
                n_clusters=self.teleport_clusters,
                per_cluster=self.teleport_per_cluster,
                max_seeds=self.teleport_max_seeds,
            )
            self.last_atlas_triggered = True
            self.atlas_trigger_count += 1
            self.last_atlas_empty_skips = int(self.atlas.last_empty_skips)
            self.last_atlas_probes = int(self.atlas.last_nonempty_probes)
            atlas_evals = int(self.atlas.last_centroid_evals) + int(seeds.size)
            remain = max(budget - self.last_graph_dist_evals, 1) if use_budget else 0
            if seeds.size:
                seed_ids, seed_d, seed_stats = self._graph_search(
                    query,
                    mask,
                    k=k,
                    mode=mode,
                    budget=remain,
                    cfg=cfg,
                    seeds=seeds,
                    sprt_enable=False,
                )
                out_ids, out_d = merge_topk(out_ids, out_d, seed_ids, seed_d, max(k, self.ef_search))
                stats = SearchStats(
                    dist_evals=int(stats.dist_evals) + int(seed_stats.dist_evals) + atlas_evals,
                    hops=int(stats.hops) + int(seed_stats.hops),
                    sprt_abort=True,
                    budget_abort=bool(stats.budget_abort or seed_stats.budget_abort),
                    sprt_passes=stats.sprt_passes,
                    sprt_obs=stats.sprt_obs,
                )
                self.last_graph_dist_evals = int(stats.dist_evals) - atlas_evals
            else:
                stats = SearchStats(
                    dist_evals=int(stats.dist_evals) + atlas_evals,
                    hops=stats.hops,
                    sprt_abort=True,
                    budget_abort=stats.budget_abort,
                    sprt_passes=stats.sprt_passes,
                    sprt_obs=stats.sprt_obs,
                )

        matching_hits = 0
        if out_ids.size:
            matching_hits = int(np.count_nonzero(mask[out_ids] != 0))

        cutover_kind = None
        if use_cutover:
            if stats.sprt_abort:
                cutover_kind = "sprt_cutover"
            elif use_budget and (stats.budget_abort or self.last_graph_dist_evals >= budget):
                cutover_kind = "budget_cutover"
            elif matching_hits < min(k, n_match):
                cutover_kind = "budget_cutover"

        if cutover_kind is not None:
            # Residual QuantCutover over A \ visited. Enable the v3 residual path.
            self.use_teleport = True
            try:
                exact_ids, exact_d, stats = self._cutover_scan(
                    query, ids, out_ids, out_d, k, stats, cutover_kind
                )
            finally:
                self.use_teleport = False
            self.last_cutover = cutover_kind
            self.cutover.record(cutover_kind)
            return self._keep_matching(exact_ids, exact_d, stats)

        self.last_cutover = "graph_completed"
        self.cutover.record("graph_completed")
        if out_ids.size:
            keep = mask[out_ids] != 0
            out_ids = out_ids[keep]
            out_d = out_d[keep]
        if out_ids.size > k:
            out_ids = out_ids[:k]
            out_d = out_d[:k]
        return self._keep_matching(out_ids, out_d, stats)


def make_atlas_method(index: HNSWIndex, **kwargs) -> AtlasAdaptiveHNSW:
    kwargs.setdefault("name", "AtlasAdaptiveHNSW+QuantCutover")
    kwargs.setdefault("trigger_policy", "WaldSPRT")
    return AtlasAdaptiveHNSW(index, **kwargs)


def make_atlas_policy(index: HNSWIndex, trigger_policy: str, **kwargs) -> AtlasAdaptiveHNSW:
    kwargs["trigger_policy"] = trigger_policy
    kwargs.setdefault("name", f"AtlasAdaptiveHNSW+QuantCutover[{trigger_policy}]")
    return AtlasAdaptiveHNSW(index, **kwargs)


__all__ = [
    "AtlasAdaptiveHNSW",
    "make_atlas_method",
    "make_atlas_policy",
]
