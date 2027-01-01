"""Baselines and AdaptiveBridgeHNSW share the graph and return matching IDs."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.index.acorn import ACORN1
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.cost_bounded import CostBoundedAdaptiveHNSW
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.postfilter import PostFilterHNSW
from filtered_ann_lab.index.racorn import RACORN1
from filtered_ann_lab.workloads.filters import generate_predicate_workload


def _assert_matching(ids, mask):
    for i in ids:
        assert mask[int(i)] == 1


def test_unfiltered_hnsw_recall(small_dataset, small_index):
    exact = ExactSIMD(small_dataset.vectors)
    all_ids = np.arange(small_dataset.n, dtype=np.int32)
    recalls = []
    for q in small_dataset.queries:
        truth, _, _ = exact.search(q, all_ids, k=10)
        pred, _, stats = small_index.search(q, ef=48, k=10)
        recalls.append(recall_at_k(pred, truth, k=10))
        assert stats.dist_evals > 0
        assert stats.hops > 0
    assert float(np.mean(recalls)) >= 0.80


def test_all_methods_return_matching_ids(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "positive", 0.20, predicate_type="equality", seed=9
    )
    fq = wl.queries[0]
    exact = ExactSIMD(small_dataset.vectors)
    post = PostFilterHNSW(small_index, ef_search=48, overfetch=8)
    bitset = BitsetHNSW(small_index, ef_search=48)
    acorn = ACORN1(small_index, ef_search=48, twohop_cap=8)
    racorn = RACORN1(small_index, ef_search=48, twohop_cap=8)
    adaptive = CostBoundedAdaptiveHNSW(
        small_index, use_ema=False, ef_search=48, exact_scan_threshold=32
    )
    adaptive_b = CostBoundedAdaptiveHNSW(
        small_index, use_ema=True, ef_search=48, exact_scan_threshold=32
    )

    truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
    assert truth.size == min(10, fq.matching_ids.size)

    for pred in (
        exact.search(fq.query, fq.matching_ids, k=10)[0],
        post.search(fq.query, fq.matching_mask, k=10)[0],
        bitset.search(fq.query, fq.matching_mask, k=10)[0],
        acorn.search(fq.query, fq.matching_mask, k=10)[0],
        racorn.search(fq.query, fq.matching_mask, k=10)[0],
    ):
        _assert_matching(pred, fq.matching_mask)
        assert pred.size <= 10

    adaptive.install_predicate_index(wl.index)
    pred, _, _ = adaptive.search(
        fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
    )
    _assert_matching(pred, fq.matching_mask)

    adaptive_b.install_predicate_index(wl.index)
    pred_b, _, _ = adaptive_b.search(
        fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
    )
    _assert_matching(pred_b, fq.matching_mask)


def test_exact_floor_gives_perfect_recall(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.05, predicate_type="range", seed=11
    )
    fq = next(q for q in wl.queries if q.matching_ids.size >= 10)
    exact = ExactSIMD(small_dataset.vectors)
    adaptive = CostBoundedAdaptiveHNSW(
        small_index, use_ema=False, ef_search=32, exact_scan_threshold=10_000
    )
    adaptive.install_predicate_index(wl.index)
    pred, _, _ = adaptive.search(fq.query, k=10, predicate=fq.predicate)
    truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
    assert recall_at_k(pred, truth, k=10) == 1.0
    assert adaptive.last_cutover == "exact_floor"


def test_graph_visibility(small_index):
    nbrs = small_index.neighbors(0, layer=0)
    assert nbrs.ndim == 1
    assert small_index.entry_point >= 0
    assert small_index.max_level >= 0
    assert small_index.graph_nbytes() > 0
