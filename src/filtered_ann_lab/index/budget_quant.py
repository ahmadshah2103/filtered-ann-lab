"""BudgetQuantHNSW: Occam hybrid with a hard work budget and 1-bit QuantCutover.

No Wald-SPRT detector and no Anchor Atlas. Search is:
  Roaring predicate index -> upfront SIMD/quant floor -> HNSW walk under
  ``dist_evals <= alpha * |A|`` -> 1-bit packed scan of ``A \\ visited`` ->
  top-``4k`` FP32 rerank.
"""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.atlas import AnchorAtlas
from filtered_ann_lab.index.cost_bounded import CostBoundedAdaptiveHNSW
from filtered_ann_lab.index.hnsw import HNSWIndex, SearchStats
from filtered_ann_lab.index.kernels import MODE_BITSET, MODE_RACORN
from filtered_ann_lab.workloads.predicates import Predicate


class BudgetQuantHNSW(CostBoundedAdaptiveHNSW):
    """Pure Occam champion: budget + QuantCutover, no SPRT, no Atlas."""

    def __init__(
        self,
        index: HNSWIndex,
        *,
        ef_search: int = 100,
        exact_scan_threshold: int = 2048,
        high_selectivity: float = 0.20,
        work_budget_alpha: float = 1.0,
        sidecar_kind: str = "binary",
        rerank_k: int = 4000,
        calibrate_budget: bool = True,
        name: str | None = None,
        **kwargs,
    ) -> None:
        kwargs.pop("use_ema", None)
        kwargs.pop("use_teleport", None)
        kwargs.pop("use_quant_cutover", None)
        super().__init__(
            index,
            use_ema=False,
            ef_search=ef_search,
            exact_scan_threshold=exact_scan_threshold,
            high_selectivity=high_selectivity,
            work_budget_alpha=work_budget_alpha,
            use_teleport=True,
            use_quant_cutover=True,
            calibrate_budget=calibrate_budget,
            sidecar_kind=sidecar_kind,
            rerank_k=rerank_k,
            name=name or "BudgetQuantHNSW",
            **kwargs,
        )
        self.use_sprt = False
        self.atlas = None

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
        high_s = sel >= self.high_selectivity
        mode = MODE_BITSET if high_s else MODE_RACORN

        out_ids, out_d, stats = self.index.search_filtered(
            query,
            mask,
            ef=max(self.ef_search, k),
            mode=mode,
            k=None,
            acorn_twohop_cap=self.twohop_cap,
            seeds=None,
            sprt_enable=False,
            bridge_neigh=self.bridge_neigh,
            bridge_deg=self.bridge_deg,
            use_bridges=False,
            dist_budget=budget,
            racorn_b=self.racorn_b,
        )
        self.last_graph_dist_evals = int(stats.dist_evals)

        matching_hits = 0
        if out_ids.size:
            matching_hits = int(np.count_nonzero(mask[out_ids] != 0))

        if stats.budget_abort or self.last_graph_dist_evals >= budget:
            cutover_kind = "budget_cutover"
        elif matching_hits < min(k, n_match):
            cutover_kind = "budget_cutover"
        else:
            # Graph completion is approximate on hard geometry. Fill A \ visited
            # with the 1-bit sidecar so filtered Recall@10 stays exact.
            cutover_kind = "graph_completed"

        exact_ids, exact_d, stats = self._cutover_scan(
            query, ids, out_ids, out_d, k, stats, cutover_kind
        )
        self.last_cutover = cutover_kind
        self.cutover.record(cutover_kind)
        return self._keep_matching(exact_ids, exact_d, stats)


class AtlasBudgetQuantHNSW(BudgetQuantHNSW):
    """BudgetQuantHNSW plus the v4/v5 Anchor Atlas (~908 KB at N=50K).

    Query search is identical to BudgetQuantHNSW: BudgetOnly never fires
    Wald-SPRT, so the atlas is not consulted at query time. The extra bytes
    isolate the RAM/disk cost of keeping the atlas after SPRT is dropped.
    """

    def __init__(
        self,
        index: HNSWIndex,
        *,
        atlas: AnchorAtlas | None = None,
        atlas_k: int | None = None,
        atlas_seed: int = 0,
        name: str | None = None,
        **kwargs,
    ) -> None:
        super().__init__(index, name=name or "AtlasBudgetQuantHNSW", **kwargs)
        self.atlas = atlas if atlas is not None else AnchorAtlas(
            index.vectors, k=atlas_k, seed=atlas_seed
        )
        self.last_atlas_triggered = False

    def index_nbytes(self) -> int:
        return super().index_nbytes() + self.atlas.nbytes()


def make_budget_quant_method(index: HNSWIndex, **kwargs) -> BudgetQuantHNSW:
    kwargs.setdefault("name", "BudgetQuantHNSW")
    return BudgetQuantHNSW(index, **kwargs)


def make_atlas_budget_quant_method(index: HNSWIndex, **kwargs) -> AtlasBudgetQuantHNSW:
    kwargs.setdefault("name", "AtlasBudgetQuantHNSW")
    return AtlasBudgetQuantHNSW(index, **kwargs)


__all__ = [
    "AtlasBudgetQuantHNSW",
    "BudgetQuantHNSW",
    "make_atlas_budget_quant_method",
    "make_budget_quant_method",
]
