"""End-to-end general predicate-filtered ANN benchmark runner."""

from __future__ import annotations

import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any

import numpy as np

from filtered_ann_lab.bench.metrics import latency_percentiles_ms, percentile_value, recall_at_k
from filtered_ann_lab.index.acorn import ACORN1
from filtered_ann_lab.index.atlas_hnsw import make_atlas_method
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.cost_bounded import (
    CostBoundedAdaptiveHNSW,
    make_quant_method,
    make_teleport_method,
)
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.ivf_rabitq import make_ivf_method, make_soar_ivf_method
from filtered_ann_lab.index.postfilter import PostFilterHNSW
from filtered_ann_lab.index.racorn import RACORN1
from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_predicate_workload,
)
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES, bitmap_to_ids
from filtered_ann_lab.workloads.vectors import DATASET_KINDS, generate_dataset

METHODS = (
    "ExactSIMD",
    "PostFilterHNSW",
    "BitsetHNSW",
    "ACORN1",
    "RACORN1",
    "CostBoundedAdaptiveHNSW",
    "CostBoundedAdaptiveHNSW+Teleport",
    "CostBoundedAdaptiveHNSW+Teleport+QuantCutover",
    "AtlasAdaptiveHNSW+QuantCutover",
    "BitmapPrunedIVF-RaBitQ",
    "SOAR-BitmapIVF-RaBitQ",
)

COST_BOUNDED_METHODS = (
    "CostBoundedAdaptiveHNSW",
    "CostBoundedAdaptiveHNSW+Teleport",
    "CostBoundedAdaptiveHNSW+Teleport+QuantCutover",
    "AtlasAdaptiveHNSW+QuantCutover",
)

IVF_METHODS = (
    "BitmapPrunedIVF-RaBitQ",
    "SOAR-BitmapIVF-RaBitQ",
)

ADAPTIVE_METHODS = COST_BOUNDED_METHODS + IVF_METHODS

TIMING_BOUNDARY = (
    "Every method is charged identically for runtime Roaring predicate evaluation, "
    "match-id materialization, and mask fill, then for the search itself. "
    "Reported latency is end-to-end query time, not a pre-materialized match array."
)


def _mean(xs: list[float]) -> float:
    return float(sum(xs) / len(xs)) if xs else 0.0


def _time_call(fn):
    t0 = time.perf_counter()
    out = fn()
    t1 = time.perf_counter()
    return out, t1 - t0


class PredicateEvalWorkspace:
    """Shared runtime predicate evaluation used by every timed method."""

    def __init__(self, n: int) -> None:
        self.n = n
        self.mask = np.zeros(n, dtype=np.uint8)

    def evaluate(self, pindex, predicate) -> tuple[np.ndarray, np.ndarray, object]:
        bitmap = pindex.evaluate(predicate)
        ids = bitmap_to_ids(bitmap)
        self.mask.fill(0)
        if ids.size:
            self.mask[ids] = 1
        return ids, self.mask, bitmap


def _cell_from_runs(recalls, lats, dists, cutover=None) -> dict[str, Any]:
    p50, p95, p99 = latency_percentiles_ms(lats)
    cell = {
        "recall": _mean(recalls),
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99,
        "mean_dist_evals": _mean(dists),
        "p99_dist_evals": percentile_value(dists, 99),
        "n": len(recalls),
    }
    if cutover is not None:
        cell["cutover"] = cutover
    return cell


def _is_cost_bounded(method_name: str) -> bool:
    return method_name in COST_BOUNDED_METHODS


def _is_ivf(method_name: str) -> bool:
    return method_name in IVF_METHODS


def _is_adaptive(method_name: str) -> bool:
    return method_name in ADAPTIVE_METHODS


def _eval_method_on_filter_queries(method_name, method, exact, workload, k: int, workspace):
    queries = workload.queries
    recalls: list[float] = []
    lats: list[float] = []
    dists: list[float] = []
    graph_dists: list[float] = []
    pindex = workload.index

    def _run(fq):
        ids, mask, bitmap = workspace.evaluate(pindex, fq.predicate)
        if method_name == "ExactSIMD":
            return method.search(fq.query, ids, k=k)
        if _is_cost_bounded(method_name):
            method.bind_matches(ids, bitmap)
            return method.search(fq.query, k=k, predicate=None, selectivity_hint=fq.selectivity)
        if _is_ivf(method_name):
            method.bind_matches(ids, bitmap)
            return method.search(fq.query, k=k)
        return method.search(fq.query, mask, k=k)

    if queries:
        _run(queries[0])

    cut_counts = {
        "exact_floor": 0,
        "sprt_cutover": 0,
        "budget_cutover": 0,
        "graph_completed": 0,
    }
    budget_ok = True
    nprobes: list[float] = []
    empty_skips: list[float] = []
    atlas_triggers = 0
    for fq in queries:
        truth_ids, _, _ = exact.search(fq.query, fq.matching_ids, k=k)
        (pred, _, stats), dt = _time_call(lambda fq=fq: _run(fq))
        if _is_cost_bounded(method_name):
            cut_counts[method.last_cutover] = cut_counts.get(method.last_cutover, 0) + 1
            graph_dists.append(float(method.last_graph_dist_evals))
            if method.last_cutover in ("sprt_cutover", "budget_cutover", "graph_completed"):
                budget = method.work_budget(int(fq.matching_ids.size))
                if method.last_graph_dist_evals > budget:
                    budget_ok = False
            if getattr(method, "last_atlas_triggered", False):
                atlas_triggers += 1
        if _is_ivf(method_name):
            nprobes.append(float(method.last_nprobe_eff))
            empty_skips.append(float(method.last_empty_skips))
            kind = method.last_cutover
            if kind == "exact_floor":
                cut_counts["exact_floor"] += 1
            elif kind == "budget_cutover":
                cut_counts["budget_cutover"] += 1
            else:
                cut_counts["graph_completed"] += 1
        recalls.append(recall_at_k(pred, truth_ids, k=k))
        lats.append(dt)
        dists.append(float(stats.dist_evals))
    cutover = None
    if _is_cost_bounded(method_name) or _is_ivf(method_name):
        total = max(sum(cut_counts.values()), 1)
        cutover = {key: cut_counts[key] / total for key in cut_counts}
        cutover["budget_respected"] = budget_ok
        if _is_cost_bounded(method_name):
            method.cutover.reset()
    cell = _cell_from_runs(recalls, lats, dists, cutover=cutover)
    cell["mean_selectivity"] = _mean([fq.selectivity for fq in queries])
    if graph_dists:
        cell["mean_graph_dist_evals"] = _mean(graph_dists)
    if nprobes:
        cell["mean_nprobe_eff"] = _mean(nprobes)
        cell["mean_empty_skips"] = _mean(empty_skips)
    if method_name == "AtlasAdaptiveHNSW+QuantCutover":
        cell["atlas_trigger_rate"] = atlas_triggers / max(len(queries), 1)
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
        ram_info = ram.get("by_method", {}).get(method, {"ratio": 1.0, "bytes": ram["plain_hnsw_bytes"]})
        nprobe = 0.0
        if method in IVF_METHODS:
            nprobe_vals = []
            for ptype in results["predicate_types"]:
                for regime in results["regimes"]:
                    for sel in results["selectivities"]:
                        cell = results["cells"][ptype][regime][str(sel)][method]
                        nprobe_vals.append(float(cell.get("mean_nprobe_eff", 0.0)))
            nprobe = _mean(nprobe_vals)
        rows.append(
            {
                "method": method,
                "recall": _avg_metric(results, method, "recall"),
                "p50_ms": _avg_metric(results, method, "p50_ms"),
                "p95_ms": _avg_metric(results, method, "p95_ms"),
                "p99_ms": _avg_metric(results, method, "p99_ms"),
                "mean_dist_evals": _avg_metric(results, method, "mean_dist_evals"),
                "sprt_cutover": cut_sprt,
                "budget_cutover": cut_budget,
                "ram_ratio": ram_info["ratio"],
                "ram_bytes": ram_info["bytes"],
                "ram_ratio_graph_vectors": ram_info.get(
                    "ratio_graph_vectors", ram_info["ratio"]
                ),
                "mean_nprobe_eff": nprobe,
            }
        )
    return rows


def _latency_violations(results: dict[str, Any], method: str) -> dict[str, int]:
    vs_exact_p50 = 0
    vs_exact_p99 = 0
    vs_bitset_p50 = 0
    beat_exact_p50 = 0
    beat_bitset_p50 = 0
    cells = 0
    recall_miss = 0
    recall_miss_098 = 0
    adv_mid_slow = 0
    adv_mid_cells = 0
    for ptype in results["predicate_types"]:
        for regime in results["regimes"]:
            for sel in results["selectivities"]:
                block = results["cells"][ptype][regime][str(sel)]
                cells += 1
                ours = block[method]
                if ours["recall"] < 0.95:
                    recall_miss += 1
                if ours["recall"] < 0.98:
                    recall_miss_098 += 1
                if ours["p50_ms"] > block["ExactSIMD"]["p50_ms"] + 1e-9:
                    vs_exact_p50 += 1
                else:
                    beat_exact_p50 += 1
                if ours["p99_ms"] > block["ExactSIMD"]["p99_ms"] + 1e-9:
                    vs_exact_p99 += 1
                if ours["p50_ms"] > block["BitsetHNSW"]["p50_ms"] + 1e-9:
                    vs_bitset_p50 += 1
                else:
                    beat_bitset_p50 += 1
                if regime == "adversarial" and sel in (0.10, 0.25):
                    adv_mid_cells += 1
                    if ours["p50_ms"] > block["ExactSIMD"]["p50_ms"] + 1e-9:
                        adv_mid_slow += 1
    return {
        "cells": cells,
        "recall_below_095": recall_miss,
        "recall_below_098": recall_miss_098,
        "slower_than_exact_p50": vs_exact_p50,
        "faster_or_eq_exact_p50": beat_exact_p50,
        "slower_than_exact_p99": vs_exact_p99,
        "slower_than_bitset_p50": vs_bitset_p50,
        "faster_or_eq_bitset_p50": beat_bitset_p50,
        "adversarial_10_25_cells": adv_mid_cells,
        "adversarial_10_25_slower_than_exact_p50": adv_mid_slow,
    }


def _takeaways(results: dict[str, Any]) -> list[str]:
    items = []
    meta = results["meta"]
    items.append(
        f"Dataset `{meta.get('dataset', 'clustered')}`: unfiltered base HNSW Recall@10 = "
        f"{meta['unfiltered_recall']:.4f} with M={meta['m']}, efConstruction={meta['ef_construction']}, "
        f"efSearch={meta['ef_search']}."
    )
    items.append(TIMING_BOUNDARY)
    ram = results["ram"]
    items.append(
        f"QuantCutover sidecar RAM is {ram.get('quant_ratio', 1.0):.3f}× plain HNSW graph "
        f"and {ram.get('quant_ratio_graph_vectors', 1.0):.3f}× graph+FP32 vectors "
        f"(sidecar kind `{ram.get('sidecar_kind', 'binary')}`)."
    )
    atlas_ratio = ram.get("atlas_ratio", 1.0)
    items.append(
        f"AtlasAdaptiveHNSW+QuantCutover RAM is {atlas_ratio:.3f}× plain HNSW graph "
        f"and {ram.get('atlas_ratio_graph_vectors', 1.0):.3f}× graph+FP32 vectors "
        f"(atlas {ram.get('atlas_bytes', 0)} bytes)."
    )
    for method in IVF_METHODS:
        info = ram.get("by_method", {}).get(method, {})
        items.append(
            f"{method}: {info.get('bytes', 0)} bytes total "
            f"({info.get('ratio', 0.0):.3f}× plain HNSW graph, "
            f"{info.get('ratio_graph_vectors', 0.0):.3f}× graph+FP32 vectors). "
            f"IVF stores no HNSW edges; FP32 vectors stay resident for exact rerank."
        )
        rec = _avg_metric(results, method, "recall")
        nprobe_vals = []
        for ptype in results["predicate_types"]:
            for regime in results["regimes"]:
                for sel in results["selectivities"]:
                    nprobe_vals.append(
                        float(
                            results["cells"][ptype][regime][str(sel)][method].get(
                                "mean_nprobe_eff", 0.0
                            )
                        )
                    )
        items.append(
            f"{method}: grid-mean Recall@10={rec:.3f}; "
            f"mean non-empty clusters probed nprobe_eff={_mean(nprobe_vals):.2f}."
        )
    for method in (
        "CostBoundedAdaptiveHNSW",
        "CostBoundedAdaptiveHNSW+Teleport",
        "CostBoundedAdaptiveHNSW+Teleport+QuantCutover",
        "AtlasAdaptiveHNSW+QuantCutover",
    ):
        viol = _latency_violations(results, method)
        rec = _avg_metric(results, method, "recall")
        items.append(
            f"{method}: grid-mean Recall@10={rec:.3f}; "
            f"{viol['faster_or_eq_exact_p50']}/{viol['cells']} cells ≤ ExactSIMD p50, "
            f"{viol['faster_or_eq_bitset_p50']}/{viol['cells']} cells ≤ BitsetHNSW p50; "
            f"{viol['recall_below_098']}/{viol['cells']} cells below 0.98 recall; "
            f"adversarial 10%–25% slower than ExactSIMD p50 in "
            f"{viol['adversarial_10_25_slower_than_exact_p50']}/{viol['adversarial_10_25_cells']} cells."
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


def _ram_block(index, methods: dict[str, Any], last_workload) -> dict[str, Any]:
    graph_bytes = index.graph_nbytes()
    vector_bytes = int(index.vectors.nbytes)
    both = graph_bytes + vector_bytes
    by_method: dict[str, dict[str, float | int]] = {}
    for name, method in methods.items():
        if _is_cost_bounded(name):
            if last_workload is not None:
                method.install_predicate_index(last_workload.index)
            nbytes = int(method.index_nbytes())
            ratio = nbytes / max(graph_bytes, 1)
            extra = nbytes - graph_bytes
            ratio_gv = (both + extra) / max(both, 1)
        elif _is_ivf(name):
            if last_workload is not None:
                method.install_predicate_index(last_workload.index)
            nbytes = int(method.index_nbytes())
            ratio = nbytes / max(graph_bytes, 1)
            ratio_gv = nbytes / max(both, 1)
        else:
            nbytes = graph_bytes
            ratio = 1.0
            ratio_gv = graph_bytes / max(both, 1)
        by_method[name] = {
            "bytes": nbytes,
            "ratio": ratio,
            "ratio_graph_vectors": ratio_gv,
        }
    quant = methods["CostBoundedAdaptiveHNSW+Teleport+QuantCutover"]
    atlas = methods["AtlasAdaptiveHNSW+QuantCutover"]
    sidecar_bytes = int(quant.sidecar.nbytes()) if quant.sidecar is not None else 0
    atlas_bytes = int(atlas.atlas.nbytes())
    return {
        "plain_hnsw_bytes": graph_bytes,
        "fp32_vector_bytes": vector_bytes,
        "graph_plus_vectors_bytes": both,
        "adaptive_bytes": by_method["CostBoundedAdaptiveHNSW"]["bytes"],
        "teleport_bytes": by_method["CostBoundedAdaptiveHNSW+Teleport"]["bytes"],
        "quant_bytes": by_method["CostBoundedAdaptiveHNSW+Teleport+QuantCutover"]["bytes"],
        "atlas_method_bytes": by_method["AtlasAdaptiveHNSW+QuantCutover"]["bytes"],
        "atlas_bytes": atlas_bytes,
        "ivf_bytes": by_method["BitmapPrunedIVF-RaBitQ"]["bytes"],
        "soar_bytes": by_method["SOAR-BitmapIVF-RaBitQ"]["bytes"],
        "sidecar_bytes": sidecar_bytes,
        "adaptive_ratio": by_method["CostBoundedAdaptiveHNSW"]["ratio"],
        "teleport_ratio": by_method["CostBoundedAdaptiveHNSW+Teleport"]["ratio"],
        "quant_ratio": by_method["CostBoundedAdaptiveHNSW+Teleport+QuantCutover"]["ratio"],
        "quant_ratio_graph_vectors": quant.ram_ratio_vs_graph_and_vectors(),
        "atlas_ratio": by_method["AtlasAdaptiveHNSW+QuantCutover"]["ratio"],
        "atlas_ratio_graph_vectors": by_method["AtlasAdaptiveHNSW+QuantCutover"][
            "ratio_graph_vectors"
        ],
        "ivf_ratio": by_method["BitmapPrunedIVF-RaBitQ"]["ratio"],
        "ivf_ratio_graph_vectors": by_method["BitmapPrunedIVF-RaBitQ"]["ratio_graph_vectors"],
        "soar_ratio": by_method["SOAR-BitmapIVF-RaBitQ"]["ratio"],
        "soar_ratio_graph_vectors": by_method["SOAR-BitmapIVF-RaBitQ"]["ratio_graph_vectors"],
        "sidecar_kind": quant.sidecar.kind if quant.sidecar is not None else "none",
        "atlas_k": int(atlas.atlas.k),
        "ivf_k": int(methods["BitmapPrunedIVF-RaBitQ"].k_clusters),
        "by_method": by_method,
        "ema_ratio": by_method["CostBoundedAdaptiveHNSW"]["ratio"],
    }


def run_dataset_benchmark(
    dataset_kind: str = "clustered",
    n_vectors: int = 50_000,
    dim: int = 384,
    n_queries: int = 50,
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
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
) -> dict[str, Any]:
    dataset = generate_dataset(
        kind=dataset_kind, n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    index = HNSWIndex(dataset.vectors, m=m, ef_construction=ef_construction, seed=seed)
    t_build0 = time.perf_counter()
    index.build()
    build_s = time.perf_counter() - t_build0
    unfiltered_recall = measure_unfiltered_recall(index, dataset.queries, ef_search, k=k)

    if exact_scan_threshold is None:
        exact_scan_threshold = int(min(8500, max(512, int(n_vectors * 0.17))))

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
    teleport = make_teleport_method(
        index,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
    )
    quant = make_quant_method(
        index,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
    )
    atlas = make_atlas_method(
        index,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
        atlas_seed=seed,
    )
    ivf = make_ivf_method(
        dataset.vectors,
        seed=seed,
        rerank_k=rerank_k,
        exact_scan_threshold=exact_scan_threshold,
    )
    soar = make_soar_ivf_method(
        dataset.vectors,
        seed=seed,
        rerank_k=rerank_k,
        exact_scan_threshold=exact_scan_threshold,
        k_clusters=ivf.k_clusters,
        centroids=ivf.centroids,
        primary=ivf.primary,
    )
    method_objs = {
        "ExactSIMD": exact,
        "PostFilterHNSW": post,
        "BitsetHNSW": bitset,
        "ACORN1": acorn,
        "RACORN1": racorn,
        "CostBoundedAdaptiveHNSW": adaptive,
        "CostBoundedAdaptiveHNSW+Teleport": teleport,
        "CostBoundedAdaptiveHNSW+Teleport+QuantCutover": quant,
        "AtlasAdaptiveHNSW+QuantCutover": atlas,
        "BitmapPrunedIVF-RaBitQ": ivf,
        "SOAR-BitmapIVF-RaBitQ": soar,
    }
    workspace = PredicateEvalWorkspace(dataset.n)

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
                for method in (adaptive, teleport, quant, atlas, ivf, soar):
                    method.install_predicate_index(wl.index)
                cells[ptype][regime][str(sel)] = {}
                for name in METHODS:
                    cells[ptype][regime][str(sel)][name] = _eval_method_on_filter_queries(
                        name, method_objs[name], exact, wl, k, workspace
                    )
                print(
                    f"[{dataset_kind}] {ptype}/{regime}/s={sel:.4f} done",
                    flush=True,
                )

    ram = _ram_block(index, method_objs, last_workload)
    results: dict[str, Any] = {
        "meta": {
            "dataset": dataset_kind,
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
            "timing_boundary": TIMING_BOUNDARY,
            "r_hw": teleport.r_hw,
            "alpha_lat": teleport.alpha_lat,
            "calibration_seconds": teleport.calibration_seconds,
            "sidecar_kind": sidecar_kind,
            "rerank_k": rerank_k,
            "atlas_k": int(atlas.atlas.k),
            "ivf_k": int(ivf.k_clusters),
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
    results["win_loss"] = {
        method: _latency_violations(results, method) for method in ADAPTIVE_METHODS
    }
    results["takeaways"] = _takeaways(results)
    return results


def run_benchmark(
    n_vectors: int = 50_000,
    dim: int = 384,
    n_queries: int = 50,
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
    datasets: tuple[str, ...] = DATASET_KINDS,
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
) -> dict[str, Any]:
    t_all0 = time.perf_counter()
    dataset_results: dict[str, Any] = {}
    build_total = 0.0
    job_kwargs = dict(
        n_vectors=n_vectors,
        dim=dim,
        n_queries=n_queries,
        k=k,
        m=m,
        ef_construction=ef_construction,
        ef_search=ef_search,
        seed=seed,
        selectivities=selectivities,
        regimes=regimes,
        predicate_types=predicate_types,
        exact_scan_threshold=exact_scan_threshold,
        work_budget_alpha=work_budget_alpha,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
    )
    # Two 50K HNSW builds dominate wall time; run independent datasets in parallel.
    if len(datasets) > 1 and n_vectors >= 10_000:
        with ProcessPoolExecutor(max_workers=min(2, len(datasets))) as pool:
            futs = {
                kind: pool.submit(run_dataset_benchmark, dataset_kind=kind, **job_kwargs)
                for kind in datasets
            }
            for kind in datasets:
                dataset_results[kind] = futs[kind].result()
                build_total += float(dataset_results[kind]["meta"]["build_seconds"])
    else:
        for kind in datasets:
            block = run_dataset_benchmark(dataset_kind=kind, **job_kwargs)
            dataset_results[kind] = block
            build_total += float(block["meta"]["build_seconds"])

    primary = dataset_results[datasets[0]]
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
            "build_seconds": build_total,
            "exact_scan_threshold": primary["meta"]["exact_scan_threshold"],
            "work_budget_alpha": work_budget_alpha,
            "unfiltered_recall": primary["meta"]["unfiltered_recall"],
            "timing_boundary": TIMING_BOUNDARY,
            "datasets": list(datasets),
            "sidecar_kind": sidecar_kind,
            "rerank_k": rerank_k,
            "wall_seconds": 0.0,
            "version": "v4",
        },
        "methods": list(METHODS),
        "datasets": dataset_results,
        # Back-compat aliases for the first dataset.
        "regimes": primary["regimes"],
        "selectivities": primary["selectivities"],
        "predicate_types": primary["predicate_types"],
        "cells": primary["cells"],
        "ram": primary["ram"],
        "pareto": primary["pareto"],
        "takeaways": [],
    }
    takeaways = []
    for kind, block in dataset_results.items():
        takeaways.append(f"## Dataset `{kind}`")
        takeaways.extend(block["takeaways"])
    results["takeaways"] = takeaways
    results["meta"]["wall_seconds"] = time.perf_counter() - t_all0
    for block in dataset_results.values():
        block["meta"]["wall_seconds"] = results["meta"]["wall_seconds"]
    return results
