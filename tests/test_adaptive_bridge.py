"""Legacy AdaptiveBridgeHNSW coverage kept so the v1 hybrid still evaluates predicates."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.index.adaptive_bridge import AdaptiveBridgeHNSW
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES


def test_ram_overhead_ratio_under_budget(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.10, predicate_type="compound", seed=2
    )
    adaptive = AdaptiveBridgeHNSW(small_index, use_bridges=False)
    bridged = AdaptiveBridgeHNSW(small_index, use_bridges=True)
    adaptive.install_predicate_index(wl.index)
    bridged.install_predicate_index(wl.index)
    assert bridged.ram_overhead_ratio() < 1.3
    assert adaptive.ram_overhead_ratio() < 1.3
    assert bridged.index_nbytes() >= adaptive.index_nbytes()


def test_overlay_is_predicate_agnostic(small_index):
    bridged = AdaptiveBridgeHNSW(small_index, use_bridges=True)
    # Overlay exists before any predicate is installed.
    assert bridged.hub_ids.size > 0
    assert int(bridged.bridge_deg.sum()) > 0


def test_adaptive_bridge_returns_only_predicate_matches(small_dataset, small_index):
    exact = ExactSIMD(small_dataset.vectors)
    adaptive = AdaptiveBridgeHNSW(
        small_index, use_bridges=True, ef_search=32, exact_scan_threshold=16
    )
    for ptype in PREDICATE_TYPES:
        wl = generate_predicate_workload(
            small_dataset, "positive", 0.20, predicate_type=ptype, seed=4
        )
        adaptive.install_predicate_index(wl.index)
        fq = wl.queries[0]
        pred, _, _ = adaptive.search(
            fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
        )
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
        assert truth.size > 0


def test_adaptive_bridge_adversarial_recall_with_sprt_or_floor(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.15, predicate_type="equality", seed=8
    )
    exact = ExactSIMD(small_dataset.vectors)
    adaptive = AdaptiveBridgeHNSW(
        small_index, use_bridges=False, ef_search=48, exact_scan_threshold=8
    )
    adaptive.install_predicate_index(wl.index)
    recalls = []
    for fq in wl.queries:
        if fq.matching_ids.size < 10:
            continue
        pred, _, _ = adaptive.search(
            fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
        )
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
        recalls.append(recall_at_k(pred, truth, 10))
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
    assert recalls
    # SPRT / exact cutover should keep adversarial recall well above graph-only collapse.
    assert float(np.mean(recalls)) >= 0.80
