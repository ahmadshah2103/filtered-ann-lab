"""End-to-end general predicate-filtered ANN benchmark runner."""

from __future__ import annotations

import time
from typing import Any

from filtered_ann_lab.bench.metrics import percentiles_ms, recall_at_k
from filtered_ann_lab.index.acorn import ACORN1
from filtered_ann_lab.index.adaptive_bridge import AdaptiveBridgeHNSW
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.postfilter import PostFilterHNSW
from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_predicate_workload,
)
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset

METHODS = (
    "ExactSIMD",
    "PostFilterHNSW",
    "BitsetHNSW",
    "ACORN1",
    "AdaptiveBridgeHNSW",
    "AdaptiveBridgeHNSW+Bridges",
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


def _eval_method_on_filter_queries(method_name, method, exact, workload, k: int):
    queries = workload.queries
    recalls: list[float] = []
    lats: list[float] = []
    dists: list[float] = []
    if queries:
        q0 = queries[0]
        if method_name == "ExactSIMD":
            method.search(q0.query, q0.matching_ids, k=k)
        elif method_name.startswith("AdaptiveBridge"):
            method.install_predicate_index(workload.index)
            method.search(q0.query, k=k, predicate=q0.predicate, selectivity_hint=q0.selectivity)
        else:
            method.search(q0.query, q0.matching_mask, k=k)

    cut_counts = {"exact_floor": 0, "sprt_cutover": 0, "graph_completed": 0}
    for fq in queries:
        truth_ids, _, _ = exact.search(fq.query, fq.matching_ids, k=k)
        if method_name == "ExactSIMD":
            (pred, _, stats), dt = _time_call(
                lambda fq=fq: method.search(fq.query, fq.matching_ids, k=k)
            )
        elif method_name.startswith("AdaptiveBridge"):
            method.install_predicate_index(workload.index)

            def _run(fq=fq, method=method):
                return method.search(
                    fq.query, k=k, predicate=fq.predicate, selectivity_hint=fq.selectivity
                )

            (pred, _, stats), dt = _time_call(_run)
            cut_counts[method.last_cutover] = cut_counts.get(method.last_cutover, 0) + 1
        else:
            (pred, _, stats), dt = _time_call(
                lambda fq=fq: method.search(fq.query, fq.matching_mask, k=k)
            )
        recalls.append(recall_at_k(pred, truth_ids, k=k))
        lats.append(dt)
        dists.append(float(stats.dist_evals))
    cutover = None
    if method_name.startswith("AdaptiveBridge"):
        total = max(sum(cut_counts.values()), 1)
        cutover = {key: cut_counts[key] / total for key in cut_counts}
        method.cutover.exact_floor = 0
        method.cutover.sprt_cutover = 0
        method.cutover.graph_completed = 0
    cell = _cell_from_runs(recalls, lats, dists, cutover=cutover)
    cell["mean_selectivity"] = _mean([fq.selectivity for fq in queries])
    return cell


def _takeaways(results: dict[str, Any]) -> list[str]:
    items = []
    ram = results["ram"]
    items.append(
        f"Predicate-agnostic overlay + predicate index use "
        f"{ram['bridge_ratio']:.3f}× plain HNSW graph RAM (budget 1.3×)."
    )
    mid = [0.005, 0.01, 0.05, 0.10]

    def avg_recall(method: str, regime: str, ptype: str) -> float:
        vals = []
        block = results["cells"].get(ptype, {}).get(regime, {})
        for sel in mid:
            key = str(sel)
            if key in block:
                vals.append(block[key][method]["recall"])
        return _mean(vals)

    if "equality" in results["cells"] and "adversarial" in results["cells"]["equality"]:
        ab = avg_recall("AdaptiveBridgeHNSW", "adversarial", "equality")
        ac = avg_recall("ACORN1", "adversarial", "equality")
        pf = avg_recall("PostFilterHNSW", "adversarial", "equality")
        items.append(
            f"Equality adversarial 0.5%–10% mean Recall@10: AdaptiveBridgeHNSW={ab:.3f}, "
            f"ACORN1={ac:.3f}, PostFilterHNSW={pf:.3f}."
        )
        abb = avg_recall("AdaptiveBridgeHNSW+Bridges", "adversarial", "equality")
        ex = avg_recall("ExactSIMD", "adversarial", "equality")
        items.append(
            f"Overlay ablation on the same adversarial equality band: "
            f"AdaptiveBridgeHNSW+Bridges={abb:.3f} vs ExactSIMD={ex:.3f}."
        )
    items.append(
        "ExactSIMD is the recall ceiling (1.000). AdaptiveBridgeHNSW evaluates the "
        "runtime predicate into a Roaring match set and uses the exact SIMD floor "
        "whenever |A| is below the calibrated threshold."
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
    predicate_types: tuple[str, ...] = PREDICATE_TYPES,
    exact_scan_threshold: int | None = None,
) -> dict[str, Any]:
    dataset = generate_clustered_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    index = HNSWIndex(dataset.vectors, m=m, ef_construction=ef_construction, seed=seed)
    t_build0 = time.perf_counter()
    index.build()
    build_s = time.perf_counter() - t_build0

    if exact_scan_threshold is None:
        exact_scan_threshold = int(min(2500, max(512, n_vectors // 20)))

    exact = ExactSIMD(dataset.vectors)
    post = PostFilterHNSW(index, ef_search=ef_search, overfetch=8)
    bitset = BitsetHNSW(index, ef_search=ef_search)
    acorn = ACORN1(index, ef_search=ef_search, twohop_cap=m)
    adaptive = AdaptiveBridgeHNSW(
        index,
        use_bridges=False,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
    )
    adaptive_b = AdaptiveBridgeHNSW(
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
        "AdaptiveBridgeHNSW": adaptive,
        "AdaptiveBridgeHNSW+Bridges": adaptive_b,
    }

    cells: dict[str, Any] = {}
    last_workload = None
    attr_cache: dict[str, tuple] = {}
    for ptype in predicate_types:
        cells[ptype] = {}
        for regime in regimes:
            cells[ptype][regime] = {}
            if regime not in attr_cache:
                base = generate_predicate_workload(
                    dataset, regime, selectivities[0], predicate_type=ptype, seed=seed
                )
                attr_cache[regime] = (base.attrs, base.index)
            attrs, pindex = attr_cache[regime]
            for sel in selectivities:
                wl = generate_predicate_workload(
                    dataset,
                    regime,
                    sel,
                    predicate_type=ptype,
                    seed=seed,
                    attrs=attrs,
                    pindex=pindex,
                )
                last_workload = wl
                cells[ptype][regime][str(sel)] = {}
                for name in METHODS:
                    cells[ptype][regime][str(sel)][name] = _eval_method_on_filter_queries(
                        name, method_objs[name], exact, wl, k
                    )

    if last_workload is not None:
        adaptive.install_predicate_index(last_workload.index)
        adaptive_b.install_predicate_index(last_workload.index)

    ram = {
        "plain_hnsw_bytes": index.graph_nbytes(),
        "adaptive_bytes": adaptive.index_nbytes(),
        "bridge_bytes": adaptive_b.index_nbytes(),
        "adaptive_ratio": adaptive.ram_overhead_ratio(),
        "bridge_ratio": adaptive_b.ram_overhead_ratio(),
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
        "predicate_types": list(predicate_types),
        "cells": cells,
        "ram": ram,
    }
    results["takeaways"] = _takeaways(results)
    return results
