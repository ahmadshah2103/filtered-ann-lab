"""Baselines and EpochBridgeHNSW share the graph and return authorized IDs."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.index.acorn import ACORN1
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.epoch_bridge import EpochBridgeHNSW
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.postfilter import PostFilterHNSW
from filtered_ann_lab.workloads.filters import generate_filter_workload


def _assert_authorized(ids, mask):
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


def test_all_methods_return_authorized_ids(small_dataset, small_index):
    wl = generate_filter_workload(small_dataset, "positive", 0.20, seed=9)
    fq = wl.queries[0]
    exact = ExactSIMD(small_dataset.vectors)
    post = PostFilterHNSW(small_index, ef_search=48, overfetch=8)
    bitset = BitsetHNSW(small_index, ef_search=48)
    acorn = ACORN1(small_index, ef_search=48, twohop_cap=8)
    epoch = EpochBridgeHNSW(small_index, use_bridges=False, ef_search=48, exact_scan_threshold=32)
    epoch_b = EpochBridgeHNSW(small_index, use_bridges=True, ef_search=48, exact_scan_threshold=32)

    truth, _, _ = exact.search(fq.query, fq.authorized_ids, k=10)
    assert truth.size == 10

    for method, pred in (
        ("ExactSIMD", exact.search(fq.query, fq.authorized_ids, k=10)[0]),
        ("PostFilter", post.search(fq.query, fq.authorized_mask, k=10)[0]),
        ("Bitset", bitset.search(fq.query, fq.authorized_mask, k=10)[0]),
        ("ACORN1", acorn.search(fq.query, fq.authorized_mask, k=10)[0]),
    ):
        _assert_authorized(pred, fq.authorized_mask)
        assert pred.size <= 10

    epoch.install_flat_bitmap(fq.authorized_ids)
    pred, _, _ = epoch.search(fq.query, k=10, selectivity_hint=fq.selectivity)
    _assert_authorized(pred, fq.authorized_mask)

    epoch_b.install_flat_bitmap(fq.authorized_ids)
    pred_b, _, _ = epoch_b.search(fq.query, k=10, selectivity_hint=fq.selectivity)
    _assert_authorized(pred_b, fq.authorized_mask)


def test_exact_floor_gives_perfect_recall(small_dataset, small_index):
    wl = generate_filter_workload(small_dataset, "adversarial", 0.05, seed=11)
    fq = wl.queries[0]
    exact = ExactSIMD(small_dataset.vectors)
    epoch = EpochBridgeHNSW(
        small_index, use_bridges=False, ef_search=32, exact_scan_threshold=10_000
    )
    epoch.install_flat_bitmap(fq.authorized_ids)
    pred, _, _ = epoch.search(fq.query, k=10)
    truth, _, _ = exact.search(fq.query, fq.authorized_ids, k=10)
    assert recall_at_k(pred, truth, k=10) == 1.0
    assert epoch.last_cutover == "exact_floor"


def test_graph_visibility(small_index):
    nbrs = small_index.neighbors(0, layer=0)
    assert nbrs.ndim == 1
    assert small_index.entry_point >= 0
    assert small_index.max_level >= 0
    assert small_index.graph_nbytes() > 0
