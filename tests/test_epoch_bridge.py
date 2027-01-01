"""Epoch-locked revocation, RAM overhead, and EpochBridge search."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.bench.metrics import leak_rate, recall_at_k
from filtered_ann_lab.index.epoch_bridge import EpochBridgeHNSW, bitmap_to_ids
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.workloads.filters import generate_filter_workload
from filtered_ann_lab.workloads.hierarchy import generate_hierarchy_workload, union_ids


def test_ram_overhead_ratio_under_budget(small_dataset, small_index):
    wl = generate_hierarchy_workload(small_dataset, n_narrow=4, n_union=4, seed=2)
    epoch = EpochBridgeHNSW(small_index, use_bridges=False)
    bridged = EpochBridgeHNSW(small_index, use_bridges=True)
    epoch.install_hierarchy(wl.hierarchy.path_of, wl.hierarchy.node_members)
    bridged.install_hierarchy(wl.hierarchy.path_of, wl.hierarchy.node_members)
    assert bridged.ram_overhead_ratio() < 1.3
    assert epoch.ram_overhead_ratio() < 1.3
    assert bridged.index_nbytes() >= epoch.index_nbytes()


def test_revocation_leak_rate_is_zero(small_dataset, small_index):
    wl = generate_hierarchy_workload(
        small_dataset, n_narrow=4, n_union=6, n_revoke_steps=12, seed=3
    )
    bridge = EpochBridgeHNSW(
        small_index, use_bridges=True, ef_search=32, exact_scan_threshold=64
    )
    bridge.install_hierarchy(wl.hierarchy.path_of, wl.hierarchy.node_members)
    returned = []
    allowed = []
    seq = wl.revoke_sequence
    bridge.grant(list(seq[0]))
    for step, roots in enumerate(seq):
        if step == 0:
            bridge.grant(list(roots))
        else:
            prev = set(seq[step - 1])
            dropped = tuple(prev - set(roots))
            if dropped:
                bridge.revoke(list(dropped))
            bridge.grant(list(roots))
        q = small_dataset.queries[step % small_dataset.queries.shape[0]]
        ids, _, _ = bridge.search(q, k=10)
        live = set(int(x) for x in bitmap_to_ids(bridge._auth_bitmap))
        returned.append(ids)
        allowed.append(live)
        for i in ids:
            assert int(i) in live
    assert leak_rate(returned, allowed) == 0.0


def test_epoch_bumps_on_revoke(small_dataset, small_index):
    wl = generate_hierarchy_workload(small_dataset, n_narrow=2, n_union=2, seed=4)
    bridge = EpochBridgeHNSW(small_index, use_bridges=False)
    bridge.install_hierarchy(wl.hierarchy.path_of, wl.hierarchy.node_members)
    roots = wl.union_queries[0].roots
    bridge.grant(list(roots))
    e1 = bridge.epoch
    bridge.revoke([roots[0]])
    assert bridge.epoch == e1 + 1
    live = set(int(x) for x in bridge.authorized_ids())
    dropped = set(int(x) for x in union_ids(wl.hierarchy, (roots[0],)))
    remaining_roots = tuple(r for r in roots if r != roots[0])
    still = set(int(x) for x in union_ids(wl.hierarchy, remaining_roots))
    # IDs exclusive to the revoked root must be gone.
    exclusive = dropped - still
    assert exclusive.isdisjoint(live)


def test_epoch_bridge_adversarial_recall_with_sprt_or_floor(small_dataset, small_index):
    wl = generate_filter_workload(small_dataset, "adversarial", 0.15, seed=8)
    exact = ExactSIMD(small_dataset.vectors)
    # Force graph+SPRT path by setting a tiny exact floor.
    epoch = EpochBridgeHNSW(
        small_index, use_bridges=False, ef_search=48, exact_scan_threshold=8
    )
    recalls = []
    for fq in wl.queries:
        epoch.install_flat_bitmap(fq.authorized_ids)
        pred, _, _ = epoch.search(fq.query, k=10, selectivity_hint=fq.selectivity)
        truth, _, _ = exact.search(fq.query, fq.authorized_ids, k=10)
        recalls.append(recall_at_k(pred, truth, 10))
        for i in pred:
            assert fq.authorized_mask[int(i)] == 1
    # Query-neighborhood SPRT cutover to exact scan keeps adversarial recall high.
    assert float(np.mean(recalls)) >= 0.90
    assert epoch.cutover.sprt_cutover + epoch.cutover.exact_floor >= 1
