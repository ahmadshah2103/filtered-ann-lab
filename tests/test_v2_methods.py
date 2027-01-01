"""v2 contenders: unfiltered recall, work-budget invariant, RACORN-1, CostBounded, EMA."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.index.cost_bounded import CostBoundedAdaptiveHNSW
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.kernels import MODE_BITSET, MODE_RACORN
from filtered_ann_lab.index.racorn import RACORN1
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES


def test_unfiltered_base_hnsw_recall_at_least_097(recall_dataset, recall_index):
    exact = ExactSIMD(recall_dataset.vectors)
    all_ids = np.arange(recall_dataset.n, dtype=np.int32)
    recalls = []
    for q in recall_dataset.queries:
        truth, _, _ = exact.search(q, all_ids, k=10)
        pred, _, stats = recall_index.search(q, ef=100, k=10)
        recalls.append(recall_at_k(pred, truth, k=10))
        assert stats.dist_evals > 0
    assert float(np.mean(recalls)) >= 0.97


def test_hard_work_budget_bounds_graph_dist_evals(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.40, predicate_type="equality", seed=12
    )
    fq = next(q for q in wl.queries if q.matching_ids.size >= 40)
    alpha = 0.5
    method = CostBoundedAdaptiveHNSW(
        small_index,
        use_ema=False,
        ef_search=48,
        exact_scan_threshold=8,
        high_selectivity=0.20,
        work_budget_alpha=alpha,
    )
    method.install_predicate_index(wl.index)
    budget = method.work_budget(int(fq.matching_ids.size))
    _, _, stats = small_index.search_filtered(
        fq.query,
        fq.matching_mask,
        ef=48,
        mode=MODE_BITSET,
        k=10,
        dist_budget=budget,
        sprt_enable=False,
    )
    assert stats.dist_evals <= budget
    if stats.dist_evals >= budget:
        assert stats.budget_abort

    pred, _, _ = method.search(
        fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
    )
    if method.last_cutover in ("sprt_cutover", "budget_cutover", "graph_completed"):
        assert method.last_graph_dist_evals <= budget
    for i in pred:
        assert fq.matching_mask[int(i)] == 1


def test_budget_cutover_is_recorded_separately_from_sprt(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.35, predicate_type="range", seed=13
    )
    method = CostBoundedAdaptiveHNSW(
        small_index,
        use_ema=False,
        ef_search=64,
        exact_scan_threshold=4,
        work_budget_alpha=0.05,
        high_selectivity=0.20,
    )
    method.install_predicate_index(wl.index)
    kinds = set()
    for fq in wl.queries:
        if fq.matching_ids.size < 10:
            continue
        method.search(fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity)
        kinds.add(method.last_cutover)
        if method.last_cutover != "exact_floor":
            assert method.last_graph_dist_evals <= method.work_budget(int(fq.matching_ids.size))
    assert "budget_cutover" in kinds or "sprt_cutover" in kinds or "exact_floor" in kinds


def test_racorn1_returns_only_matching_ids(small_dataset, small_index):
    racorn = RACORN1(small_index, ef_search=48, twohop_cap=8)
    exact = ExactSIMD(small_dataset.vectors)
    for regime in ("uncorrelated", "adversarial"):
        wl = generate_predicate_workload(
            small_dataset, regime, 0.10, predicate_type="equality", seed=14
        )
        fq = wl.queries[0]
        pred, _, stats = racorn.search(fq.query, fq.matching_mask, k=10)
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
        assert truth.size > 0
        assert stats.dist_evals > 0


def test_cost_bounded_and_ema_return_matching_ids_and_recall(small_dataset, small_index):
    exact = ExactSIMD(small_dataset.vectors)
    plain = CostBoundedAdaptiveHNSW(
        small_index, use_ema=False, ef_search=48, exact_scan_threshold=16
    )
    ema = CostBoundedAdaptiveHNSW(
        small_index, use_ema=True, ef_search=48, exact_scan_threshold=16
    )
    assert ema.ram_overhead_ratio() < 1.3
    assert int(ema.bridge_deg.sum()) > 0
    for ptype in PREDICATE_TYPES:
        wl = generate_predicate_workload(
            small_dataset, "positive", 0.25, predicate_type=ptype, seed=15
        )
        plain.install_predicate_index(wl.index)
        ema.install_predicate_index(wl.index)
        recalls = []
        for fq in wl.queries:
            if fq.matching_ids.size < 10:
                continue
            pred, _, _ = plain.search(
                fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
            )
            pred_e, _, _ = ema.search(
                fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
            )
            for i in pred:
                assert fq.matching_mask[int(i)] == 1
            for i in pred_e:
                assert fq.matching_mask[int(i)] == 1
            truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
            recalls.append(recall_at_k(pred, truth, 10))
        assert recalls
        assert float(np.mean(recalls)) >= 0.70


def test_high_selectivity_path_skips_empty_results(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.50, predicate_type="compound", seed=16
    )
    method = CostBoundedAdaptiveHNSW(
        small_index,
        use_ema=False,
        ef_search=48,
        exact_scan_threshold=8,
        high_selectivity=0.20,
    )
    method.install_predicate_index(wl.index)
    fq = wl.queries[0]
    pred, _, stats = method.search(
        fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
    )
    assert pred.size > 0
    assert stats.dist_evals > 0
    # RACORN mode remains available on the shared kernel.
    ids, _, _ = small_index.search_filtered(
        fq.query, fq.matching_mask, ef=32, mode=MODE_RACORN, k=10
    )
    for i in ids:
        assert fq.matching_mask[int(i)] == 1
