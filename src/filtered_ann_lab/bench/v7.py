"""v7 experiments: UpfrontQuantExactSIMD killer baseline, QuantGraphBudgetHNSW, 1M probe."""

from __future__ import annotations

import time
from typing import Any

from filtered_ann_lab.bench.footprint import (
    cpu_percentiles_ms,
    serialize_fp32_vectors,
    serialize_predicate_index,
    serialize_sidecar,
    storage_block_for_methods,
    time_call_cpu,
)
from filtered_ann_lab.bench.metrics import latency_percentiles_ms, recall_at_k
from filtered_ann_lab.bench.runner import (
    TIMING_BOUNDARY,
    PredicateEvalWorkspace,
    _mean,
    measure_unfiltered_recall,
)
from filtered_ann_lab.bench.v6 import default_exact_scan_threshold
from filtered_ann_lab.index.budget_quant import make_budget_quant_method
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.quant import QuantizedSidecar
from filtered_ann_lab.index.quant_graph import make_quant_graph_method
from filtered_ann_lab.index.racorn import RACORN1
from filtered_ann_lab.index.upfront_quant import make_upfront_quant_method
from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_predicate_workload,
)
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES
from filtered_ann_lab.workloads.real_embeddings import try_load_public_embeddings
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset

V7_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "BudgetQuantHNSW",
    "QuantGraphBudgetHNSW",
    "RACORN1",
)

GRAPH_BUDGET_METHODS: tuple[str, ...] = ("BudgetQuantHNSW", "QuantGraphBudgetHNSW")
SCALE_NS: tuple[int, ...] = (50_000, 100_000, 200_000)
PROBE_SELECTIVITIES: tuple[float, ...] = (0.01, 0.05, 0.10, 0.25)
RERANK_SWEEP: tuple[int, ...] = (4000, 8000, 16000)


def _cell_metrics(recalls, lats, dists, cpus=None) -> dict[str, Any]:
    p50, _, p99 = latency_percentiles_ms(lats)
    cell = {
        "recall": _mean(recalls),
        "p50_ms": p50,
        "p99_ms": p99,
        "mean_dist_evals": _mean(dists),
        "n": len(recalls),
    }
    if cpus is not None:
        cpu_p50, cpu_p99, cpu_mean = cpu_percentiles_ms(cpus)
        cell["cpu_p50_ms"] = cpu_p50
        cell["cpu_p99_ms"] = cpu_p99
        cell["cpu_mean_ms"] = cpu_mean
    return cell


def _is_budget(method_name: str) -> bool:
    return method_name in GRAPH_BUDGET_METHODS


def _eval_method(method_name, method, exact, workload, k: int, workspace) -> dict[str, Any]:
    queries = workload.queries
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    dists: list[float] = []
    pindex = workload.index

    def _run(fq):
        ids, mask, bitmap = workspace.evaluate(pindex, fq.predicate)
        if method_name == "ExactSIMD":
            return method.search(fq.query, ids, k=k)
        if method_name == "UpfrontQuantExactSIMD":
            return method.search(fq.query, ids, k=k)
        if _is_budget(method_name):
            method.install_predicate_index(pindex)
            method.bind_matches(ids, bitmap)
            return method.search(fq.query, k=k, predicate=None, selectivity_hint=fq.selectivity)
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
    for fq in queries:
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=k)
        (pred, _, stats), dt, cpu_dt = time_call_cpu(lambda fq=fq: _run(fq))
        if _is_budget(method_name):
            cut_counts[method.last_cutover] = cut_counts.get(method.last_cutover, 0) + 1
            if method.last_cutover in ("budget_cutover", "graph_completed"):
                budget = method.work_budget(int(fq.matching_ids.size))
                if method.last_graph_dist_evals > budget:
                    budget_ok = False
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
        dists.append(float(stats.dist_evals))
    cell = _cell_metrics(recalls, lats, dists, cpus=cpus)
    cell["mean_selectivity"] = _mean([fq.selectivity for fq in queries])
    if _is_budget(method_name):
        total = max(sum(cut_counts.values()), 1)
        cell["cutover"] = {key: cut_counts[key] / total for key in cut_counts}
        cell["cutover"]["budget_respected"] = budget_ok
        method.cutover.reset()
    return cell


def _ram_block(index, methods: dict[str, Any], last_workload, sidecar) -> dict[str, Any]:
    graph = int(index.graph_nbytes()) if index is not None else 0
    vectors = int(methods["ExactSIMD"].vectors.nbytes)
    both = graph + vectors
    sidecar_bytes = int(sidecar.nbytes()) if sidecar is not None else 0
    pred_bytes = 0
    if last_workload is not None:
        pred_bytes = int(last_workload.index.nbytes())
    by_method: dict[str, dict[str, float | int]] = {}
    for name, method in methods.items():
        if name == "ExactSIMD":
            nbytes = vectors + pred_bytes
            ratio = nbytes / max(graph, 1)
            ratio_gv = nbytes / max(both, 1)
        elif name == "UpfrontQuantExactSIMD":
            nbytes = vectors + sidecar_bytes + pred_bytes
            ratio = nbytes / max(graph, 1)
            ratio_gv = nbytes / max(both, 1)
        elif _is_budget(name):
            if last_workload is not None:
                method.install_predicate_index(last_workload.index)
            nbytes = int(method.index_nbytes()) + vectors
            extra = int(method.index_nbytes()) - graph
            ratio = int(method.index_nbytes()) / max(graph, 1)
            ratio_gv = (both + extra) / max(both, 1)
        else:
            nbytes = both + pred_bytes
            ratio = (graph + pred_bytes) / max(graph, 1)
            ratio_gv = nbytes / max(both, 1)
        by_method[name] = {
            "bytes": nbytes,
            "ratio": ratio,
            "ratio_graph_vectors": ratio_gv,
        }
    return {
        "plain_hnsw_bytes": graph,
        "fp32_vector_bytes": vectors,
        "graph_plus_vectors_bytes": both,
        "sidecar_bytes": sidecar_bytes,
        "predicate_index_bytes": pred_bytes,
        "budget_bytes": by_method.get("BudgetQuantHNSW", {}).get("bytes", 0),
        "quant_graph_bytes": by_method.get("QuantGraphBudgetHNSW", {}).get("bytes", 0),
        "upfront_bytes": by_method.get("UpfrontQuantExactSIMD", {}).get("bytes", 0),
        "budget_ratio": by_method.get("BudgetQuantHNSW", {}).get("ratio", 0.0),
        "quant_graph_ratio": by_method.get("QuantGraphBudgetHNSW", {}).get("ratio", 0.0),
        "by_method": by_method,
    }


def _avg_metric(block: dict[str, Any], method: str, key: str) -> float:
    vals = []
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                vals.append(block["cells"][ptype][regime][str(sel)][method][key])
    return _mean(vals)


def _min_metric(block: dict[str, Any], method: str, key: str) -> float:
    vals = []
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                vals.append(block["cells"][ptype][regime][str(sel)][method][key])
    return float(min(vals)) if vals else 0.0


def _pareto_rows(block: dict[str, Any]) -> list[dict[str, Any]]:
    ram = block["ram"]
    rows = []
    for method in block["methods"]:
        info = ram["by_method"][method]
        rows.append(
            {
                "method": method,
                "recall": _avg_metric(block, method, "recall"),
                "min_recall": _min_metric(block, method, "recall"),
                "p50_ms": _avg_metric(block, method, "p50_ms"),
                "p99_ms": _avg_metric(block, method, "p99_ms"),
                "cpu_p50_ms": _avg_metric(block, method, "cpu_p50_ms"),
                "cpu_p99_ms": _avg_metric(block, method, "cpu_p99_ms"),
                "cpu_mean_ms": _avg_metric(block, method, "cpu_mean_ms"),
                "mean_dist_evals": _avg_metric(block, method, "mean_dist_evals"),
                "ram_bytes": info["bytes"],
                "ram_ratio": info["ratio"],
                "ram_ratio_graph_vectors": info["ratio_graph_vectors"],
            }
        )
    return rows


def _win_loss(block: dict[str, Any], method: str) -> dict[str, int]:
    vs_exact = 0
    beat_exact = 0
    vs_upfront = 0
    beat_upfront = 0
    vs_budget = 0
    beat_budget = 0
    cells = 0
    recall_miss = 0
    worst_recall = 1.0
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                cell_block = block["cells"][ptype][regime][str(sel)]
                cells += 1
                ours = cell_block[method]
                worst_recall = min(worst_recall, float(ours["recall"]))
                if ours["recall"] < 0.98:
                    recall_miss += 1
                if ours["p50_ms"] > cell_block["ExactSIMD"]["p50_ms"] + 1e-9:
                    vs_exact += 1
                else:
                    beat_exact += 1
                if "UpfrontQuantExactSIMD" in cell_block:
                    if ours["p50_ms"] > cell_block["UpfrontQuantExactSIMD"]["p50_ms"] + 1e-9:
                        vs_upfront += 1
                    else:
                        beat_upfront += 1
                if "BudgetQuantHNSW" in cell_block and method != "BudgetQuantHNSW":
                    if ours["p50_ms"] > cell_block["BudgetQuantHNSW"]["p50_ms"] + 1e-9:
                        vs_budget += 1
                    else:
                        beat_budget += 1
    return {
        "cells": cells,
        "recall_below_098": recall_miss,
        "worst_recall": worst_recall,
        "slower_than_exact_p50": vs_exact,
        "faster_or_eq_exact_p50": beat_exact,
        "slower_than_upfront_p50": vs_upfront,
        "faster_or_eq_upfront_p50": beat_upfront,
        "slower_than_budget_p50": vs_budget,
        "faster_or_eq_budget_p50": beat_budget,
    }


def _scale_queries(n_vectors: int, q_50k: int, q_scale: int) -> int:
    return q_50k if n_vectors <= 50_000 else q_scale


def _scale_ef_construction(n_vectors: int, ef_50k: int, ef_scale: int) -> int:
    return ef_50k if n_vectors <= 50_000 else ef_scale


def run_predicate_suite(
    dataset,
    *,
    dataset_name: str,
    n_queries: int,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 200,
    ef_search: int = 100,
    seed: int = 0,
    selectivities: tuple[float, ...] = SELECTIVITIES,
    regimes: tuple[str, ...] = CORRELATION_REGIMES,
    predicate_types: tuple[str, ...] = PREDICATE_TYPES,
    exact_scan_threshold: int | None = None,
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
    residual_on_complete: bool = True,
    source_meta: dict[str, Any] | None = None,
    rerank_sweep: bool = False,
) -> dict[str, Any]:
    n_vectors = int(dataset.n)
    dim = int(dataset.dim)
    if exact_scan_threshold is None:
        exact_scan_threshold = default_exact_scan_threshold(n_vectors)

    index = HNSWIndex(dataset.vectors, m=m, ef_construction=ef_construction, seed=seed)
    t_build0 = time.perf_counter()
    cpu_build0 = time.process_time()
    index.build()
    build_cpu_s = time.process_time() - cpu_build0
    build_s = time.perf_counter() - t_build0
    unfiltered = measure_unfiltered_recall(index, dataset.queries, ef_search, k=k)

    t_side0 = time.perf_counter()
    cpu_side0 = time.process_time()
    sidecar = QuantizedSidecar(dataset.vectors, kind=sidecar_kind, rerank_k=rerank_k)
    budget = make_budget_quant_method(
        index,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
    )
    # Reuse the BudgetQuant sidecar so QuantGraph adds 0 extra RAM.
    if budget.sidecar is not None:
        sidecar = budget.sidecar
    quant_graph = make_quant_graph_method(
        index,
        sidecar=sidecar,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
        residual_on_complete=residual_on_complete,
    )
    upfront = make_upfront_quant_method(
        dataset.vectors, sidecar=sidecar, sidecar_kind=sidecar_kind, rerank_k=rerank_k
    )
    sidecar_cpu_s = time.process_time() - cpu_side0
    sidecar_s = time.perf_counter() - t_side0

    exact = ExactSIMD(dataset.vectors)
    racorn = RACORN1(index, ef_search=ef_search, twohop_cap=m)
    methods = {
        "ExactSIMD": exact,
        "UpfrontQuantExactSIMD": upfront,
        "BudgetQuantHNSW": budget,
        "QuantGraphBudgetHNSW": quant_graph,
        "RACORN1": racorn,
    }
    workspace = PredicateEvalWorkspace(dataset.n)
    cells: dict[str, Any] = {}
    last_workload = None
    attr_cache: dict[str, tuple] = {}
    sweep_cells: dict[str, Any] = {}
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
                for method in (budget, quant_graph):
                    method.install_predicate_index(wl.index)
                cells[ptype][regime][str(sel)] = {}
                for name in V7_METHODS:
                    cells[ptype][regime][str(sel)][name] = _eval_method(
                        name, methods[name], exact, wl, k, workspace
                    )
                if rerank_sweep and ptype == "equality" and regime == "uncorrelated":
                    sweep_cells[str(sel)] = _rerank_sweep_cell(
                        upfront, exact, wl, k, workspace, RERANK_SWEEP
                    )
                print(f"[{dataset_name} N={n_vectors}] {ptype}/{regime}/s={sel:.4f} done", flush=True)

    ram = _ram_block(index, methods, last_workload, sidecar)
    storage = storage_block_for_methods(
        index,
        list(V7_METHODS),
        predicate_index=last_workload.index if last_workload is not None else None,
        sidecar=sidecar,
        atlas=None,
    )
    block: dict[str, Any] = {
        "meta": {
            "dataset": dataset_name,
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": n_queries,
            "k": k,
            "m": m,
            "ef_construction": ef_construction,
            "ef_search": ef_search,
            "seed": seed,
            "build_seconds": build_s,
            "build_wall_s": build_s,
            "build_cpu_s": build_cpu_s,
            "sidecar_build_seconds": sidecar_s,
            "sidecar_build_cpu_s": sidecar_cpu_s,
            "exact_scan_threshold": exact_scan_threshold,
            "unfiltered_recall": unfiltered,
            "timing_boundary": TIMING_BOUNDARY,
            "sidecar_kind": sidecar_kind,
            "rerank_k": rerank_k,
            "r_hw": float(budget.r_hw),
            "alpha_lat": float(budget.alpha_lat),
            "quant_graph_r_hw": float(quant_graph.r_hw),
            "quant_graph_alpha_lat": float(quant_graph.alpha_lat),
            "quant_graph_floor_fp32_ms": float(quant_graph.floor_fp32_ms),
            "quant_graph_floor_quant_ms": float(quant_graph.floor_quant_ms),
            "quant_graph_use_fp32_floor": bool(quant_graph.use_fp32_floor),
            "residual_on_complete": bool(residual_on_complete),
            "source": source_meta or {},
        },
        "methods": list(V7_METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": cells,
        "ram": ram,
        "storage": storage,
        "rerank_sweep": sweep_cells,
    }
    block["pareto"] = _pareto_rows(block)
    block["win_loss"] = {method: _win_loss(block, method) for method in V7_METHODS}
    return block


def _rerank_sweep_cell(upfront, exact, workload, k, workspace, rerank_ks) -> dict[str, Any]:
    out: dict[str, Any] = {}
    pindex = workload.index
    for rk in rerank_ks:
        recalls = []
        lats = []
        cpus = []
        dists = []
        for fq in workload.queries:
            truth, _, _ = exact.search(fq.query, fq.matching_ids, k=k)

            def _run(fq=fq, rk=rk):
                ids, _, _ = workspace.evaluate(pindex, fq.predicate)
                return upfront.search(fq.query, ids, k=k, rerank_k=rk)

            (pred, _, stats), dt, cpu_dt = time_call_cpu(_run)
            recalls.append(recall_at_k(pred, truth, k=k))
            lats.append(dt)
            cpus.append(cpu_dt)
            dists.append(float(stats.dist_evals))
        out[str(rk)] = _cell_metrics(recalls, lats, dists, cpus=cpus)
    return out


def run_million_probe(
    n_vectors: int = 1_000_000,
    dim: int = 384,
    n_queries: int = 20,
    k: int = 10,
    seed: int = 0,
    selectivities: tuple[float, ...] = PROBE_SELECTIVITIES,
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
    predicate_type: str = "equality",
    regime: str = "uncorrelated",
) -> dict[str, Any]:
    """1M UpfrontQuantExactSIMD latency probe. No HNSW graph is built."""
    t0 = time.perf_counter()
    cpu0 = time.process_time()
    dataset = generate_hard_intrinsic_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    gen_wall = time.perf_counter() - t0
    gen_cpu = time.process_time() - cpu0

    t_side0 = time.perf_counter()
    cpu_side0 = time.process_time()
    sidecar = QuantizedSidecar(dataset.vectors, kind=sidecar_kind, rerank_k=rerank_k)
    sidecar_wall = time.perf_counter() - t_side0
    sidecar_cpu = time.process_time() - cpu_side0

    exact = ExactSIMD(dataset.vectors)
    upfront = make_upfront_quant_method(
        dataset.vectors, sidecar=sidecar, sidecar_kind=sidecar_kind, rerank_k=rerank_k
    )
    workspace = PredicateEvalWorkspace(dataset.n)
    cells: dict[str, Any] = {}
    last_workload = None
    attr_cache: dict[str, tuple] = {}
    for sel in selectivities:
        if regime not in attr_cache:
            base = generate_predicate_workload(
                dataset, regime, sel, predicate_type=predicate_type, seed=seed
            )
            attr_cache[regime] = (base.attrs, base.index)
        attrs, pindex = attr_cache[regime]
        wl = generate_predicate_workload(
            dataset,
            regime,
            sel,
            predicate_type=predicate_type,
            seed=seed,
            attrs=attrs,
            pindex=pindex,
        )
        last_workload = wl
        cells[str(sel)] = {}
        for name, method in (("ExactSIMD", exact), ("UpfrontQuantExactSIMD", upfront)):
            cells[str(sel)][name] = _eval_method(name, method, exact, wl, k, workspace)
        sweep = _rerank_sweep_cell(upfront, exact, wl, k, workspace, RERANK_SWEEP)
        cells[str(sel)]["rerank_sweep"] = sweep
        print(f"[1M probe] {predicate_type}/{regime}/s={sel:.2f} done", flush=True)

    vectors = int(dataset.vectors.nbytes)
    sidecar_bytes = int(sidecar.nbytes())
    pred_bytes = int(last_workload.index.nbytes()) if last_workload is not None else 0
    ram = {
        "fp32_vector_bytes": vectors,
        "sidecar_bytes": sidecar_bytes,
        "predicate_index_bytes": pred_bytes,
        "plain_hnsw_bytes": 0,
        "upfront_bytes": vectors + sidecar_bytes + pred_bytes,
        "by_method": {
            "ExactSIMD": {
                "bytes": vectors + pred_bytes,
                "ratio": 0.0,
                "ratio_graph_vectors": 0.0,
            },
            "UpfrontQuantExactSIMD": {
                "bytes": vectors + sidecar_bytes + pred_bytes,
                "ratio": 0.0,
                "ratio_graph_vectors": 0.0,
            },
        },
    }
    pindex = last_workload.index if last_workload is not None else None
    components = {
        "hnsw_graph": {"raw_bytes": 0, "compressed_bytes": 0},
        "fp32_vectors": {
            "raw_bytes": serialize_fp32_vectors(dataset.vectors, compressed=False),
            "compressed_bytes": serialize_fp32_vectors(dataset.vectors, compressed=True),
        },
        "roaring_predicate_index": {
            "raw_bytes": serialize_predicate_index(pindex, compressed=False) if pindex else 0,
            "compressed_bytes": serialize_predicate_index(pindex, compressed=True) if pindex else 0,
        },
        "quant_1bit_sidecar": {
            "raw_bytes": serialize_sidecar(sidecar, compressed=False),
            "compressed_bytes": serialize_sidecar(sidecar, compressed=True),
        },
        "anchor_atlas": {"raw_bytes": 0, "compressed_bytes": 0},
        "ivf_lists": {"raw_bytes": 0, "compressed_bytes": 0},
    }
    by_method = {}
    for method, names in (
        ("ExactSIMD", ("fp32_vectors", "roaring_predicate_index")),
        ("UpfrontQuantExactSIMD", ("fp32_vectors", "roaring_predicate_index", "quant_1bit_sidecar")),
    ):
        raw = int(sum(components[n]["raw_bytes"] for n in names))
        comp = int(sum(components[n]["compressed_bytes"] for n in names))
        vec_raw = int(components["fp32_vectors"]["raw_bytes"])
        vec_comp = int(components["fp32_vectors"]["compressed_bytes"])
        by_method[method] = {
            "components": list(names),
            "raw_bytes": raw,
            "compressed_bytes": comp,
            "ratio_vs_plain_hnsw_raw": 0.0,
            "ratio_vs_plain_hnsw_compressed": 0.0,
            "ratio_vs_fp32_raw": raw / max(vec_raw, 1),
            "ratio_vs_fp32_compressed": comp / max(vec_comp, 1),
        }
    wall = time.perf_counter() - t0
    return {
        "meta": {
            "dataset": "hard_intrinsic",
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": n_queries,
            "k": k,
            "seed": seed,
            "predicate_type": predicate_type,
            "regime": regime,
            "selectivities": list(selectivities),
            "rerank_k": rerank_k,
            "sidecar_kind": sidecar_kind,
            "generate_wall_s": gen_wall,
            "generate_cpu_s": gen_cpu,
            "sidecar_build_seconds": sidecar_wall,
            "sidecar_build_cpu_s": sidecar_cpu,
            "build_seconds": sidecar_wall,
            "build_wall_s": sidecar_wall,
            "build_cpu_s": sidecar_cpu,
            "wall_seconds": wall,
            "hnsw_built": False,
            "timing_boundary": TIMING_BOUNDARY,
        },
        "methods": ["ExactSIMD", "UpfrontQuantExactSIMD"],
        "cells": cells,
        "ram": ram,
        "storage": {
            "components": components,
            "by_method": by_method,
            "plain_hnsw_raw_bytes": 0,
            "plain_hnsw_compressed_bytes": 0,
            "fp32_raw_bytes": int(components["fp32_vectors"]["raw_bytes"]),
            "fp32_compressed_bytes": int(components["fp32_vectors"]["compressed_bytes"]),
        },
    }


def _crossover_analysis(scaling: dict[str, Any], probe: dict[str, Any] | None) -> dict[str, Any]:
    """Find where graph methods beat UpfrontQuantExactSIMD, by N and selectivity."""
    rows = []
    graph_wins_any = False
    for n_key, block in scaling.get("by_n", {}).items():
        n_vectors = int(n_key)
        for ptype in block["predicate_types"]:
            for regime in block["regimes"]:
                for sel in block["selectivities"]:
                    cell = block["cells"][ptype][regime][str(sel)]
                    up = cell["UpfrontQuantExactSIMD"]["p50_ms"]
                    bq = cell["BudgetQuantHNSW"]["p50_ms"]
                    qg = cell["QuantGraphBudgetHNSW"]["p50_ms"]
                    bq_win = bq + 1e-9 < up
                    qg_win = qg + 1e-9 < up
                    if bq_win or qg_win:
                        graph_wins_any = True
                    rows.append(
                        {
                            "n_vectors": n_vectors,
                            "predicate_type": ptype,
                            "regime": regime,
                            "selectivity": sel,
                            "upfront_p50_ms": up,
                            "budget_p50_ms": bq,
                            "quant_graph_p50_ms": qg,
                            "budget_beats_upfront": bq_win,
                            "quant_graph_beats_upfront": qg_win,
                            "budget_recall": cell["BudgetQuantHNSW"]["recall"],
                            "quant_graph_recall": cell["QuantGraphBudgetHNSW"]["recall"],
                            "upfront_recall": cell["UpfrontQuantExactSIMD"]["recall"],
                        }
                    )
    def _above_floor(row: dict[str, Any]) -> bool:
        n_vectors = int(row["n_vectors"])
        floor = default_exact_scan_threshold(n_vectors)
        return float(row["selectivity"]) * n_vectors > floor

    above = [r for r in rows if _above_floor(r)]
    first_budget = next((r for r in above if r["budget_beats_upfront"]), None)
    first_quant = next((r for r in above if r["quant_graph_beats_upfront"]), None)
    probe_rows = []
    if probe is not None:
        for sel, cell in probe.get("cells", {}).items():
            probe_rows.append(
                {
                    "n_vectors": probe["meta"]["n_vectors"],
                    "selectivity": float(sel),
                    "upfront_p50_ms": cell["UpfrontQuantExactSIMD"]["p50_ms"],
                    "upfront_p99_ms": cell["UpfrontQuantExactSIMD"]["p99_ms"],
                    "upfront_cpu_p50_ms": cell["UpfrontQuantExactSIMD"].get("cpu_p50_ms", 0.0),
                    "upfront_recall": cell["UpfrontQuantExactSIMD"]["recall"],
                    "exact_p50_ms": cell["ExactSIMD"]["p50_ms"],
                    "exact_recall": cell["ExactSIMD"]["recall"],
                }
            )
    return {
        "graph_beats_upfront_anywhere_50k_200k": graph_wins_any,
        "first_budget_win": first_budget,
        "first_quant_graph_win": first_quant,
        "n_cells": len(rows),
        "budget_win_cells": sum(1 for r in rows if r["budget_beats_upfront"]),
        "quant_graph_win_cells": sum(1 for r in rows if r["quant_graph_beats_upfront"]),
        "above_floor_cells": len(above),
        "budget_win_cells_above_floor": sum(1 for r in above if r["budget_beats_upfront"]),
        "quant_graph_win_cells_above_floor": sum(1 for r in above if r["quant_graph_beats_upfront"]),
        "graph_beats_upfront_above_floor": any(
            r["budget_beats_upfront"] or r["quant_graph_beats_upfront"] for r in above
        ),
        "cells": rows,
        "million_probe": probe_rows,
    }


def _honest_verdict(
    scaling: dict[str, Any],
    real: dict[str, Any] | None,
    probe: dict[str, Any] | None,
    crossover: dict[str, Any],
) -> list[str]:
    lines = []
    for n_key, block in scaling.get("by_n", {}).items():
        parts = []
        for method in block["methods"]:
            row = next(r for r in block["pareto"] if r["method"] == method)
            parts.append(
                f"{method} Recall@10={row['recall']:.3f} (min {row['min_recall']:.3f}) "
                f"p50={row['p50_ms']:.3f} ms p99={row['p99_ms']:.3f} ms "
                f"CPU p50={row['cpu_p50_ms']:.3f} ms"
            )
        lines.append(f"hard_intrinsic N={n_key}: " + "; ".join(parts) + ".")
        for method in ("UpfrontQuantExactSIMD", "BudgetQuantHNSW", "QuantGraphBudgetHNSW"):
            wl = block["win_loss"][method]
            extra = ""
            if method != "UpfrontQuantExactSIMD":
                extra = (
                    f"; ≤ UpfrontQuantExactSIMD p50 in "
                    f"{wl['faster_or_eq_upfront_p50']}/{wl['cells']} cells"
                )
            lines.append(
                f"N={n_key} {method}: {wl['recall_below_098']}/{wl['cells']} cells below 0.98 "
                f"recall (worst {wl['worst_recall']:.3f}); ≤ ExactSIMD p50 in "
                f"{wl['faster_or_eq_exact_p50']}/{wl['cells']} cells{extra}."
            )
    if real is not None:
        parts = []
        for method in real["methods"]:
            row = next(r for r in real["pareto"] if r["method"] == method)
            parts.append(
                f"{method} Recall@10={row['recall']:.3f} p50={row['p50_ms']:.3f} ms"
            )
        lines.append("glove-100-angular: " + "; ".join(parts) + ".")
    if probe is not None:
        bits = []
        for sel, cell in probe["cells"].items():
            u = cell["UpfrontQuantExactSIMD"]
            bits.append(
                f"s={float(sel):.2f} UpfrontQuant p50/p99={u['p50_ms']:.3f}/{u['p99_ms']:.3f} ms "
                f"CPU p50={u.get('cpu_p50_ms', 0.0):.3f} ms Recall@10={u['recall']:.3f}"
            )
        lines.append("1M UpfrontQuantExactSIMD probe: " + "; ".join(bits) + ".")
    lines.append(
        f"Crossover 50K–200K: BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
        f"{crossover['budget_win_cells']}/{crossover['n_cells']} cells; "
        f"QuantGraphBudgetHNSW beat UpfrontQuantExactSIMD p50 in "
        f"{crossover['quant_graph_win_cells']}/{crossover['n_cells']} cells."
    )
    lines.append(
        f"Above the exact-scan floor, BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
        f"{crossover.get('budget_win_cells_above_floor', 0)}/"
        f"{crossover.get('above_floor_cells', 0)} cells; "
        f"QuantGraphBudgetHNSW beat UpfrontQuantExactSIMD p50 in "
        f"{crossover.get('quant_graph_win_cells_above_floor', 0)}/"
        f"{crossover.get('above_floor_cells', 0)} cells. "
        f"Wins below the floor are shared-scan bookkeeping, not graph traversal."
    )
    if not crossover.get("graph_beats_upfront_above_floor"):
        lines.append(
            "Honest novelty verdict: once |A| leaves the exact-scan floor, scanning the "
            "packed 1-bit sidecar over A with a top-4k FP32 rerank (UpfrontQuantExactSIMD, "
            "zero HNSW) is the latency champion on this 50K–200K suite. Graph traversal "
            "has not crossed over by N=200K."
        )
    else:
        first = crossover["first_quant_graph_win"] or crossover["first_budget_win"]
        lines.append(
            f"Honest novelty verdict: above the exact-scan floor, graph traversal first "
            f"beats UpfrontQuantExactSIMD at N={first['n_vectors']} "
            f"{first['predicate_type']}/{first['regime']}/s={first['selectivity']}."
        )
    return lines


def run_v7_benchmark(
    n_vectors: int = 50_000,
    dim: int = 384,
    n_queries: int = 50,
    scale_queries: int = 30,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 200,
    scale_ef_construction: int = 128,
    ef_search: int = 100,
    seed: int = 0,
    scale_ns: tuple[int, ...] = SCALE_NS,
    selectivities: tuple[float, ...] = SELECTIVITIES,
    regimes: tuple[str, ...] = CORRELATION_REGIMES,
    predicate_types: tuple[str, ...] = PREDICATE_TYPES,
    exact_scan_threshold: int | None = None,
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
    residual_on_complete: bool = True,
    run_real: bool = True,
    run_probe: bool = True,
    probe_n: int = 1_000_000,
    probe_queries: int = 20,
    real_cache_dir: str | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    by_n: dict[str, Any] = {}
    for n in scale_ns:
        q = _scale_queries(n, n_queries, scale_queries)
        efc = _scale_ef_construction(n, ef_construction, scale_ef_construction)
        ds = generate_hard_intrinsic_dataset(n_vectors=n, dim=dim, n_queries=q, seed=seed)
        by_n[str(n)] = run_predicate_suite(
            ds,
            dataset_name="hard_intrinsic",
            n_queries=q,
            k=k,
            m=m,
            ef_construction=efc,
            ef_search=ef_search,
            seed=seed,
            selectivities=selectivities,
            regimes=regimes,
            predicate_types=predicate_types,
            exact_scan_threshold=exact_scan_threshold,
            sidecar_kind=sidecar_kind,
            rerank_k=rerank_k,
            residual_on_complete=residual_on_complete,
            rerank_sweep=(n == scale_ns[0]),
        )

    real_block = None
    real_meta: dict[str, Any] = {"attempted": bool(run_real), "ok": False}
    if run_real:
        try:
            real_ds, real_meta = try_load_public_embeddings(
                n_vectors=n_vectors,
                n_queries=n_queries,
                seed=seed,
                cache_dir=real_cache_dir,
            )
            real_meta["attempted"] = True
            real_meta["ok"] = True
            real_block = run_predicate_suite(
                real_ds,
                dataset_name=str(real_meta["dataset_name"]),
                n_queries=n_queries,
                k=k,
                m=m,
                ef_construction=ef_construction,
                ef_search=ef_search,
                seed=seed,
                selectivities=selectivities,
                regimes=regimes,
                predicate_types=predicate_types,
                exact_scan_threshold=exact_scan_threshold
                if exact_scan_threshold is not None
                else default_exact_scan_threshold(n_vectors),
                sidecar_kind=sidecar_kind,
                rerank_k=rerank_k,
                residual_on_complete=residual_on_complete,
                source_meta=real_meta,
                rerank_sweep=True,
            )
        except Exception as exc:  # noqa: BLE001 — record the failure honestly
            real_meta = {
                "attempted": True,
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
            }
            print(f"[real] download/load failed: {real_meta['error']}", flush=True)

    probe = None
    if run_probe:
        probe = run_million_probe(
            n_vectors=probe_n,
            dim=dim,
            n_queries=probe_queries,
            k=k,
            seed=seed,
            sidecar_kind=sidecar_kind,
            rerank_k=rerank_k,
        )

    scaling = {
        "meta": {
            "dataset": "hard_intrinsic",
            "dim": dim,
            "ns": list(scale_ns),
            "n_queries_50k": n_queries,
            "n_queries_scale": scale_queries,
            "ef_construction_50k": ef_construction,
            "ef_construction_scale": scale_ef_construction,
        },
        "by_n": by_n,
    }
    crossover = _crossover_analysis(scaling, probe)
    wall = time.perf_counter() - t0
    verdict = _honest_verdict(scaling, real_block, probe, crossover)
    hard_50k = by_n.get(str(scale_ns[0])) or next(iter(by_n.values()))
    datasets = {"hard_intrinsic": hard_50k}
    if real_block is not None:
        datasets[str(real_block["meta"]["dataset"])] = real_block
    build_total = float(sum(float(b["meta"]["build_seconds"]) for b in by_n.values()))
    if real_block is not None:
        build_total += float(real_block["meta"]["build_seconds"])
    if probe is not None:
        build_total += float(probe["meta"]["build_seconds"])
    return {
        "meta": {
            "version": "v7",
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": n_queries,
            "scale_queries": scale_queries,
            "k": k,
            "m": m,
            "ef_construction": ef_construction,
            "scale_ef_construction": scale_ef_construction,
            "ef_search": ef_search,
            "seed": seed,
            "scale_ns": list(scale_ns),
            "wall_seconds": wall,
            "build_seconds": build_total,
            "timing_boundary": TIMING_BOUNDARY,
            "sidecar_kind": sidecar_kind,
            "rerank_k": rerank_k,
            "methods": list(V7_METHODS),
            "real_embedding": real_meta,
            "probe_n": probe_n if run_probe else 0,
            "residual_on_complete": residual_on_complete,
        },
        "datasets": datasets,
        "hard_intrinsic": hard_50k,
        "scaling_curve": scaling,
        "real_public": real_block,
        "million_probe": probe,
        "crossover": crossover,
        "verdict": verdict,
        "methods": list(V7_METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": hard_50k["cells"],
        "ram": hard_50k["ram"],
        "pareto": hard_50k["pareto"],
    }


__all__ = [
    "GRAPH_BUDGET_METHODS",
    "PROBE_SELECTIVITIES",
    "RERANK_SWEEP",
    "SCALE_NS",
    "V7_METHODS",
    "run_million_probe",
    "run_predicate_suite",
    "run_v7_benchmark",
]
