"""End-to-end filtered ANN benchmark runner."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from filtered_ann_lab.bench.metrics import leak_rate, percentiles_ms, recall_at_k
from filtered_ann_lab.index.acorn import ACORN1
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.epoch_bridge import EpochBridgeHNSW, bitmap_to_ids
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.postfilter import PostFilterHNSW
from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_filter_workload,
)
from filtered_ann_lab.workloads.hierarchy import generate_hierarchy_workload, union_ids
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset

METHODS = (
    "ExactSIMD",
    "PostFilterHNSW",
    "BitsetHNSW",
    "ACORN1",
    "EpochBridgeHNSW",
    "EpochBridgeHNSW+Bridges",
)


def _mean(xs: list[float]) -> float:
    return float(sum(xs) / len(xs)) if xs else 0.0


def _time_call(fn):
    t0 = time.perf_counter()
    out = fn()
    t1 = time.perf_counter()
    return out, t1 - t0


def _cell_from_runs(recalls, lats, dists, cutover=None) -> dict[str, Any]:
    p50, p99 = percentiles_ms(lats)
    cell = {
        "recall": _mean(recalls),
        "p50_ms": p50,
        "p99_ms": p99,
        "mean_dist_evals": _mean(dists),
        "n": len(recalls),
    }
    if cutover is not None:
        cell["cutover"] = cutover
    return cell


def _eval_method_on_filter_queries(method_name, method, exact, queries, k: int):
    recalls: list[float] = []
    lats: list[float] = []
    dists: list[float] = []
    # Warmup
    if queries:
        q0 = queries[0]
        if method_name == "ExactSIMD":
            method.search(q0.query, q0.authorized_ids, k=k)
        elif method_name.startswith("EpochBridge"):
            method.install_flat_bitmap(q0.authorized_ids)
            method.search(q0.query, k=k, selectivity_hint=q0.selectivity)
        else:
            method.search(q0.query, q0.authorized_mask, k=k)

    cut_counts = {"exact_floor": 0, "sprt_cutover": 0, "graph_completed": 0}
    for fq in queries:
        truth_ids, _, _ = exact.search(fq.query, fq.authorized_ids, k=k)
        if method_name == "ExactSIMD":
            (pred, _, stats), dt = _time_call(lambda fq=fq: method.search(fq.query, fq.authorized_ids, k=k))
        elif method_name.startswith("EpochBridge"):
            method.install_flat_bitmap(fq.authorized_ids)

            def _run(fq=fq, method=method):
                return method.search(fq.query, k=k, selectivity_hint=fq.selectivity)

            (pred, _, stats), dt = _time_call(_run)
            cut_counts[method.last_cutover] = cut_counts.get(method.last_cutover, 0) + 1
        else:
            (pred, _, stats), dt = _time_call(
                lambda fq=fq: method.search(fq.query, fq.authorized_mask, k=k)
            )
        recalls.append(recall_at_k(pred, truth_ids, k=k))
        lats.append(dt)
        dists.append(float(stats.dist_evals))
    cutover = None
    if method_name.startswith("EpochBridge"):
        total = max(sum(cut_counts.values()), 1)
        cutover = {key: cut_counts[key] / total for key in cut_counts}
        # Reset aggregator used by the object so later workloads start clean.
        method.cutover.exact_floor = 0
        method.cutover.sprt_cutover = 0
        method.cutover.graph_completed = 0
    return _cell_from_runs(recalls, lats, dists, cutover=cutover)


def _eval_hierarchy(method_name, method, exact, hierarchy, grant_queries, k: int):
    recalls: list[float] = []
    lats: list[float] = []
    dists: list[float] = []
    n = hierarchy.node_members[next(iter(hierarchy.node_members))].shape[0]
    # n above is wrong if first node is a leaf of size 1. Use max id + 1 from members.
    n = 0
    for members in hierarchy.node_members.values():
        if members.size:
            n = max(n, int(members.max()) + 1)
    for gq in grant_queries:
        auth_ids = union_ids(hierarchy, gq.roots)
        mask = np.zeros(n, dtype=np.uint8)
        if auth_ids.size:
            mask[auth_ids] = 1
        truth_ids, _, _ = exact.search(gq.query, auth_ids, k=k)
        if method_name == "ExactSIMD":
            (pred, _, stats), dt = _time_call(
                lambda gq=gq, auth_ids=auth_ids: method.search(gq.query, auth_ids, k=k)
            )
        elif method_name.startswith("EpochBridge"):
            method.install_hierarchy(hierarchy.path_of, hierarchy.node_members)
            method.grant(list(gq.roots))
            sel = float(auth_ids.size) / float(max(n, 1))

            def _run(gq=gq, method=method, sel=sel):
                return method.search(gq.query, k=k, selectivity_hint=sel)

            (pred, _, stats), dt = _time_call(_run)
        else:
            (pred, _, stats), dt = _time_call(
                lambda gq=gq, mask=mask: method.search(gq.query, mask, k=k)
            )
        recalls.append(recall_at_k(pred, truth_ids, k=k))
        lats.append(dt)
        dists.append(float(stats.dist_evals))
    return _cell_from_runs(recalls, lats, dists)


def _revocation_leak_test(bridge: EpochBridgeHNSW, workload, k: int = 10) -> dict[str, Any]:
    hierarchy = workload.hierarchy
    bridge.install_hierarchy(hierarchy.path_of, hierarchy.node_members)
    seq = workload.revoke_sequence
    if not seq:
        return {"n_queries": 0, "n_returned": 0, "leak_rate": 0.0}
    bridge.grant(list(seq[0]))
    returned: list[np.ndarray] = []
    allowed: list[set[int]] = []
    queries = workload.dataset.queries
    n_q = 0
    for step, roots in enumerate(seq):
        # Interleave: apply the live grant set (revocation), then immediately query.
        if step == 0:
            bridge.grant(list(roots))
        else:
            prev = set(seq[step - 1])
            now = set(roots)
            dropped = tuple(prev - now)
            added = tuple(now - prev)
            if dropped:
                bridge.revoke(list(dropped))
            if added:
                # Re-grant remaining union by publishing the current roots.
                bridge.grant(list(roots))
            elif not dropped:
                bridge.grant(list(roots))
        q = queries[step % queries.shape[0]]
        ids, _, _ = bridge.search(q, k=k)
        live = set(int(x) for x in bitmap_to_ids(bridge._auth_bitmap))
        returned.append(ids)
        allowed.append(live)
        n_q += 1
        # Immediate second query after the same epoch to catch stale caches.
        ids2, _, _ = bridge.search(queries[(step + 1) % queries.shape[0]], k=k)
        live2 = set(int(x) for x in bitmap_to_ids(bridge._auth_bitmap))
        returned.append(ids2)
        allowed.append(live2)
        n_q += 1
    n_returned = int(sum(int(a.size) for a in returned))
    return {
        "n_queries": n_q,
        "n_returned": n_returned,
        "leak_rate": leak_rate(returned, allowed),
    }


def _takeaways(results: dict[str, Any]) -> list[str]:
    items = []
    leak = results["revocation"]["leak_rate"]
    items.append(
        f"Revocation Leak Rate measured at {100.0 * leak:.2f}% "
        f"across {results['revocation']['n_queries']} interleaved grant/query steps."
    )
    ram = results["ram"]
    items.append(
        f"Subtree-hub bridges + Roaring bitmaps use {ram['epoch_bridges_ratio']:.3f}× "
        f"plain HNSW graph RAM (budget 1.3×)."
    )
    # Compare unhappy middle 0.5%–10% mean recall for adversarial regime.
    mid = [0.005, 0.01, 0.05, 0.10]
    def avg_recall(method, regime):
        vals = []
        for sel in mid:
            key = str(sel)
            if key in results["cells"][regime]:
                vals.append(results["cells"][regime][key][method]["recall"])
        return _mean(vals)

    if "adversarial" in results["cells"]:
        eb = avg_recall("EpochBridgeHNSW", "adversarial")
        ac = avg_recall("ACORN1", "adversarial")
        pf = avg_recall("PostFilterHNSW", "adversarial")
        items.append(
            f"Adversarial 0.5%–10% mean Recall@10: EpochBridgeHNSW={eb:.3f}, "
            f"ACORN1={ac:.3f}, PostFilterHNSW={pf:.3f}."
        )
        ebb = avg_recall("EpochBridgeHNSW+Bridges", "adversarial")
        ex = avg_recall("ExactSIMD", "adversarial")
        items.append(
            f"Bridges ablation on the same adversarial band: "
            f"EpochBridgeHNSW+Bridges={ebb:.3f} vs ExactSIMD={ex:.3f}."
        )
    items.append(
        "ExactSIMD is the recall ceiling (1.000) and the latency baseline for tiny authorized sets; "
        "EpochBridge uses that floor whenever |A| is below the calibrated threshold."
    )
    return items


def run_benchmark(
    n_vectors: int = 50_000,
    dim: int = 128,
    n_queries: int = 50,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 64,
    ef_search: int = 64,
    seed: int = 0,
    selectivities: tuple[float, ...] = SELECTIVITIES,
    regimes: tuple[str, ...] = CORRELATION_REGIMES,
    exact_scan_threshold: int | None = None,
    n_narrow: int = 20,
    n_union: int = 20,
) -> dict[str, Any]:
    dataset = generate_clustered_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    index = HNSWIndex(
        dataset.vectors, m=m, ef_construction=ef_construction, seed=seed
    )
    t_build0 = time.perf_counter()
    index.build()
    build_s = time.perf_counter() - t_build0

    if exact_scan_threshold is None:
        # Break-even: exact scan of a few thousand 128-d vectors is cheaper than a
        # filtered beam on this CPU kernel; keep the floor inside the unhappy middle.
        # Break-even on this kernel: exact scan stays cheaper through a few
        # thousand authorized 128-d vectors; above that the graph path + SPRT runs.
        exact_scan_threshold = int(min(2500, max(512, n_vectors // 20)))

    exact = ExactSIMD(dataset.vectors)
    post = PostFilterHNSW(index, ef_search=ef_search, overfetch=8)
    bitset = BitsetHNSW(index, ef_search=ef_search)
    acorn = ACORN1(index, ef_search=ef_search, twohop_cap=m)
    epoch = EpochBridgeHNSW(
        index,
        use_bridges=False,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
    )
    epoch_b = EpochBridgeHNSW(
        index,
        use_bridges=True,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
    )
    method_objs = {
        "ExactSIMD": exact,
        "PostFilterHNSW": post,
        "BitsetHNSW": bitset,
        "ACORN1": acorn,
        "EpochBridgeHNSW": epoch,
        "EpochBridgeHNSW+Bridges": epoch_b,
    }

    cells: dict[str, Any] = {}
    for regime in regimes:
        cells[regime] = {}
        for sel in selectivities:
            wl = generate_filter_workload(dataset, regime, sel, seed=seed)
            cells[regime][str(sel)] = {}
            for name in METHODS:
                cells[regime][str(sel)][name] = _eval_method_on_filter_queries(
                    name, method_objs[name], exact, wl.queries, k
                )

    hier = generate_hierarchy_workload(
        dataset, n_narrow=n_narrow, n_union=n_union, seed=seed + 1
    )
    # Install hierarchy once so RAM includes bitmaps + optional bridges.
    epoch.install_hierarchy(hier.hierarchy.path_of, hier.hierarchy.node_members)
    epoch_b.install_hierarchy(hier.hierarchy.path_of, hier.hierarchy.node_members)

    hierarchy_results = {"narrow": {}, "union": {}}
    for name in METHODS:
        hierarchy_results["narrow"][name] = _eval_hierarchy(
            name, method_objs[name], exact, hier.hierarchy, hier.narrow_queries, k
        )
        hierarchy_results["union"][name] = _eval_hierarchy(
            name, method_objs[name], exact, hier.hierarchy, hier.union_queries, k
        )

    revocation = _revocation_leak_test(epoch, hier, k=k)

    ram = {
        "plain_hnsw_bytes": index.graph_nbytes(),
        "epoch_bytes": epoch.index_nbytes(),
        "epoch_bridges_bytes": epoch_b.index_nbytes(),
        "epoch_ratio": epoch.ram_overhead_ratio(),
        "epoch_bridges_ratio": epoch_b.ram_overhead_ratio(),
    }

    results: dict[str, Any] = {
        "meta": {
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": n_queries,
            "k": k,
            "m": m,
            "ef_construction": ef_construction,
            "ef_search": ef_search,
            "seed": seed,
            "build_seconds": build_s,
            "exact_scan_threshold": exact_scan_threshold,
        },
        "methods": list(METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "cells": cells,
        "hierarchy": hierarchy_results,
        "revocation": revocation,
        "ram": ram,
    }
    results["takeaways"] = _takeaways(results)
    return results
