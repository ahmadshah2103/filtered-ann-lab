"""End-to-end general predicate-filtered ANN benchmark runner."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from filtered_ann_lab.bench.metrics import percentiles_ms, recall_at_k
from filtered_ann_lab.index.acorn import ACORN1
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.cost_bounded import CostBoundedAdaptiveHNSW
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.postfilter import PostFilterHNSW
from filtered_ann_lab.index.racorn import RACORN1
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
    "RACORN1",
    "CostBoundedAdaptiveHNSW",
    "CostBoundedAdaptiveHNSW+EMA",
)

COST_BOUNDED_METHODS = ("CostBoundedAdaptiveHNSW", "CostBoundedAdaptiveHNSW+EMA")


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


def _is_cost_bounded(method_name: str) -> bool:
    return method_name.startswith("CostBoundedAdaptiveHNSW")


def _eval_method_on_filter_queries(method_name, method, exact, workload, k: int):
    queries = workload.queries
    recalls: list[float] = []
    lats: list[float] = []
    dists: list[float] = []
    graph_dists: list[float] = []
    if queries:
        q0 = queries[0]
        if method_name == "ExactSIMD":
            method.search(q0.query, q0.matching_ids, k=k)
        elif _is_cost_bounded(method_name):
            method.install_predicate_index(workload.index)
            method.search(q0.query, k=k, predicate=q0.predicate, selectivity_hint=q0.selectivity)
        else:
            method.search(q0.query, q0.matching_mask, k=k)

    cut_counts = {
        "exact_floor": 0,
        "sprt_cutover": 0,
        "budget_cutover": 0,
        "graph_completed": 0,
    }
    budget_ok = True
    for fq in queries:
        truth_ids, _, _ = exact.search(fq.query, fq.matching_ids, k=k)
        if method_name == "ExactSIMD":
            (pred, _, stats), dt = _time_call(
                lambda fq=fq: method.search(fq.query, fq.matching_ids, k=k)
            )
        elif _is_cost_bounded(method_name):
            method.install_predicate_index(workload.index)

            def _run(fq=fq, method=method):
                return method.search(
                    fq.query, k=k, predicate=fq.predicate, selectivity_hint=fq.selectivity
                )

            (pred, _, stats), dt = _time_call(_run)
            cut_counts[method.last_cutover] = cut_counts.get(method.last_cutover, 0) + 1
            graph_dists.append(float(method.last_graph_dist_evals))
            if method.last_cutover in ("sprt_cutover", "budget_cutover", "graph_completed"):
                budget = method.work_budget(int(fq.matching_ids.size))
                if method.last_graph_dist_evals > budget:
                    budget_ok = False
        else:
            (pred, _, stats), dt = _time_call(
                lambda fq=fq: method.search(fq.query, fq.matching_mask, k=k)
            )
        recalls.append(recall_at_k(pred, truth_ids, k=k))
        lats.append(dt)
        dists.append(float(stats.dist_evals))
    cutover = None
    if _is_cost_bounded(method_name):
        total = max(sum(cut_counts.values()), 1)
        cutover = {key: cut_counts[key] / total for key in cut_counts}
        cutover["budget_respected"] = budget_ok
        method.cutover.reset()
    cell = _cell_from_runs(recalls, lats, dists, cutover=cutover)
    cell["mean_selectivity"] = _mean([fq.selectivity for fq in queries])
    if graph_dists:
        cell["mean_graph_dist_evals"] = _mean(graph_dists)
    return cell


def _avg_metric(results: dict[str, Any], method: str, key: str) -> float:
    vals = []
    for ptype in results["predicate_types"]:
        for regime in results["regimes"]:
            for sel in results["selectivities"]:
                vals.append(results["cells"][ptype][regime][str(sel)][method][key])
    return _mean(vals)


def _pareto_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    ram = results["ram"]
    rows = []
    for method in results["methods"]:
        cut_sprt = 0.0
        cut_budget = 0.0
        if method in COST_BOUNDED_METHODS:
            sprt_vals = []
            bud_vals = []
            for ptype in results["predicate_types"]:
                for regime in results["regimes"]:
                    for sel in results["selectivities"]:
                        cut = results["cells"][ptype][regime][str(sel)][method]["cutover"]
                        sprt_vals.append(cut["sprt_cutover"])
                        bud_vals.append(cut["budget_cutover"])
            cut_sprt = _mean(sprt_vals)
            cut_budget = _mean(bud_vals)
        ram_ratio = 1.0
        if method == "CostBoundedAdaptiveHNSW":
            ram_ratio = ram["adaptive_ratio"]
        elif method == "CostBoundedAdaptiveHNSW+EMA":
            ram_ratio = ram["ema_ratio"]
        rows.append(
            {
                "method": method,
                "recall": _avg_metric(results, method, "recall"),
                "p50_ms": _avg_metric(results, method, "p50_ms"),
                "p99_ms": _avg_metric(results, method, "p99_ms"),
                "mean_dist_evals": _avg_metric(results, method, "mean_dist_evals"),
                "sprt_cutover": cut_sprt,
                "budget_cutover": cut_budget,
                "ram_ratio": ram_ratio,
            }
        )
    return rows


def _band_recall(results: dict[str, Any], method: str) -> float:
    vals = []
    for ptype in results["predicate_types"]:
        for regime in results["regimes"]:
            for sel in results["selectivities"]:
                vals.append(results["cells"][ptype][regime][str(sel)][method]["recall"])
    return _mean(vals)


def _latency_violations(results: dict[str, Any], method: str) -> dict[str, int]:
    vs_exact = 0
    vs_bitset = 0
    cells = 0
    recall_miss = 0
    for ptype in results["predicate_types"]:
        for regime in results["regimes"]:
            for sel in results["selectivities"]:
                block = results["cells"][ptype][regime][str(sel)]
                cells += 1
                ours = block[method]
                if ours["recall"] < 0.95:
                    recall_miss += 1
                if ours["p50_ms"] > block["ExactSIMD"]["p50_ms"] + 1e-9:
                    vs_exact += 1
                if ours["p50_ms"] > block["BitsetHNSW"]["p50_ms"] + 1e-9:
                    vs_bitset += 1
    return {
        "cells": cells,
        "recall_below_095": recall_miss,
        "slower_than_exact_p50": vs_exact,
        "slower_than_bitset_p50": vs_bitset,
    }


def _takeaways(results: dict[str, Any]) -> list[str]:
    items = []
    meta = results["meta"]
    items.append(
        f"Unfiltered base HNSW Recall@10 = {meta['unfiltered_recall']:.4f} "
        f"(target >= 0.97) with M={meta['m']}, efConstruction={meta['ef_construction']}, "
        f"efSearch={meta['ef_search']}."
    )
    ram = results["ram"]
    items.append(
        f"EMA pruned-edge overlay + predicate index use {ram['ema_ratio']:.3f}× "
        f"plain HNSW graph RAM (budget 1.3×)."
    )
    cb = _band_recall(results, "CostBoundedAdaptiveHNSW")
    ema = _band_recall(results, "CostBoundedAdaptiveHNSW+EMA")
    rac = _band_recall(results, "RACORN1")
    items.append(
        f"Grid-mean Recall@10: CostBoundedAdaptiveHNSW={cb:.3f}, "
        f"CostBoundedAdaptiveHNSW+EMA={ema:.3f}, RACORN1={rac:.3f}."
    )
    viol = _latency_violations(results, "CostBoundedAdaptiveHNSW")
    hit_recall = viol["recall_below_095"] == 0
    hit_lat = viol["slower_than_exact_p50"] == 0 and viol["slower_than_bitset_p50"] == 0
    if hit_recall and hit_lat:
        items.append(
            "CostBoundedAdaptiveHNSW reached >=0.95 Recall@10 in every 0.05%–50% cell "
            "and stayed at or below ExactSIMD and BitsetHNSW p50 latency."
        )
    else:
        items.append(
            "CostBoundedAdaptiveHNSW did not jointly hit >=0.95 Recall@10 across "
            f"0.05%–50% and <= ExactSIMD / BitsetHNSW latency: "
            f"{viol['recall_below_095']}/{viol['cells']} cells below 0.95 recall, "
            f"{viol['slower_than_exact_p50']}/{viol['cells']} cells slower than ExactSIMD p50, "
            f"{viol['slower_than_bitset_p50']}/{viol['cells']} cells slower than BitsetHNSW p50."
        )
    if ema > cb + 0.005:
        items.append(
            f"EMA pruned-edge recovery improved grid-mean recall "
            f"({ema:.3f} vs {cb:.3f} without the overlay)."
        )
    elif ema + 0.005 < cb:
        items.append(
            f"EMA pruned-edge recovery did not beat the geometry-only RACORN path "
            f"({ema:.3f} vs {cb:.3f})."
        )
    else:
        items.append(
            f"EMA pruned-edge recovery was recall-neutral versus CostBoundedAdaptiveHNSW "
            f"({ema:.3f} vs {cb:.3f})."
        )
    items.append(
        "ExactSIMD is the recall ceiling (1.000). CostBoundedAdaptiveHNSW evaluates the "
        "runtime predicate into a Roaring match set, uses the exact SIMD floor when |A| "
        "is below the calibrated threshold, and cuts graph traversal over to exact SIMD "
        "when Wald-SPRT fires or dist_evals reaches alpha * |A|."
    )
    return items


def measure_unfiltered_recall(
    index: HNSWIndex,
    queries: np.ndarray,
    ef_search: int,
    k: int = 10,
) -> float:
    exact = ExactSIMD(index.vectors)
    all_ids = np.arange(index.n, dtype=np.int32)
    recalls = []
    for q in queries:
        truth, _, _ = exact.search(q, all_ids, k=k)
        pred, _, _ = index.search(q, ef=ef_search, k=k)
        recalls.append(recall_at_k(pred, truth, k=k))
    return _mean(recalls)


def run_benchmark(
    n_vectors: int = 50_000,
    dim: int = 384,
    n_queries: int = 10,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 200,
    ef_search: int = 100,
    seed: int = 0,
    selectivities: tuple[float, ...] = SELECTIVITIES,
    regimes: tuple[str, ...] = CORRELATION_REGIMES,
    predicate_types: tuple[str, ...] = PREDICATE_TYPES,
    exact_scan_threshold: int | None = None,
    work_budget_alpha: float = 1.0,
) -> dict[str, Any]:
    t_all0 = time.perf_counter()
    dataset = generate_clustered_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    index = HNSWIndex(dataset.vectors, m=m, ef_construction=ef_construction, seed=seed)
    t_build0 = time.perf_counter()
    index.build()
    build_s = time.perf_counter() - t_build0
    unfiltered_recall = measure_unfiltered_recall(index, dataset.queries, ef_search, k=k)

    if exact_scan_threshold is None:
        exact_scan_threshold = int(min(6000, max(512, n_vectors // 10)))

    exact = ExactSIMD(dataset.vectors)
    post = PostFilterHNSW(index, ef_search=ef_search, overfetch=8)
    bitset = BitsetHNSW(index, ef_search=ef_search)
    acorn = ACORN1(index, ef_search=ef_search, twohop_cap=m)
    racorn = RACORN1(index, ef_search=ef_search, twohop_cap=m)
    adaptive = CostBoundedAdaptiveHNSW(
        index,
        use_ema=False,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        work_budget_alpha=work_budget_alpha,
    )
    adaptive_ema = CostBoundedAdaptiveHNSW(
        index,
        use_ema=True,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        work_budget_alpha=work_budget_alpha,
    )
    method_objs = {
        "ExactSIMD": exact,
        "PostFilterHNSW": post,
        "BitsetHNSW": bitset,
        "ACORN1": acorn,
        "RACORN1": racorn,
        "CostBoundedAdaptiveHNSW": adaptive,
        "CostBoundedAdaptiveHNSW+EMA": adaptive_ema,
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
        adaptive_ema.install_predicate_index(last_workload.index)

    ram = {
        "plain_hnsw_bytes": index.graph_nbytes(),
        "adaptive_bytes": adaptive.index_nbytes(),
        "ema_bytes": adaptive_ema.index_nbytes(),
        "adaptive_ratio": adaptive.ram_overhead_ratio(),
        "ema_ratio": adaptive_ema.ram_overhead_ratio(),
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
            "work_budget_alpha": work_budget_alpha,
            "unfiltered_recall": unfiltered_recall,
            "wall_seconds": 0.0,
        },
        "methods": list(METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": cells,
        "ram": ram,
    }
    results["pareto"] = _pareto_rows(results)
    results["takeaways"] = _takeaways(results)
    results["meta"]["wall_seconds"] = time.perf_counter() - t_all0
    return results
