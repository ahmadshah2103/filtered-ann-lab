"""v10 experiments: MaskSwitched-IVF vs compiled ExactSIMD, FastScan, and BudgetQuantHNSW."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from filtered_ann_lab.bench.archive import cpu_model, cpu_simd_flags
from filtered_ann_lab.bench.footprint import (
    cpu_percentiles_ms,
    serialize_fp32_vectors,
    serialize_hnsw_graph,
    serialize_predicate_index,
    serialize_sidecar,
    time_call_cpu,
)
from filtered_ann_lab.bench.metrics import latency_percentiles_ms, recall_at_k
from filtered_ann_lab.bench.runner import (
    TIMING_BOUNDARY,
    PredicateEvalWorkspace,
    _mean,
)
from filtered_ann_lab.bench.v6 import default_exact_scan_threshold
from filtered_ann_lab.bench.v9 import _fastscan_packed, _measure_unfiltered, _SidecarView
from filtered_ann_lab.c_kernels.loader import (
    C99Engine,
    C99IvfEngine,
    compile_flags,
    compile_seconds,
    isa_report,
)
from filtered_ann_lab.index.c99_methods import (
    C99ExactSIMD,
    C99UpfrontSQ4FastScan,
    make_c99_budget_quant,
)
from filtered_ann_lab.index.mask_switched import (
    make_mask_switched,
    make_mask_switched_always_fastscan,
    make_mask_switched_fixed_nprobe,
)
from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_predicate_workload,
)
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES
from filtered_ann_lab.workloads.real_embeddings import try_load_public_embeddings
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset

V10_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontSQ4FastScan",
    "BudgetQuantHNSW",
    "MaskSwitchedIVF",
    "MaskSwitchedIVF-FixedNprobe",
    "MaskSwitchedIVF-AlwaysFastScan",
)
SCAN_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
    "MaskSwitchedIVF-FixedNprobe",
    "MaskSwitchedIVF-AlwaysFastScan",
)
IVF_METHODS: tuple[str, ...] = (
    "MaskSwitchedIVF",
    "MaskSwitchedIVF-FixedNprobe",
    "MaskSwitchedIVF-AlwaysFastScan",
)
GRAPH_BUDGET_METHODS: tuple[str, ...] = ("BudgetQuantHNSW",)
SCALE_NS: tuple[int, ...] = (50_000, 100_000, 200_000)
PROBE_SELECTIVITIES: tuple[float, ...] = (0.01, 0.05, 0.10, 0.25)
PROBE_REGIMES: tuple[str, ...] = ("uncorrelated", "adversarial")
MILLION_METHODS: tuple[str, ...] = V10_METHODS


def _cell_metrics(recalls, lats, dists, cpus=None) -> dict[str, Any]:
    p50, p95, p99 = latency_percentiles_ms(lats)
    cell = {
        "recall": _mean(recalls),
        "p50_ms": p50,
        "p95_ms": p95,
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


def _eval_method(method_name, method, exact, workload, k: int, workspace) -> dict[str, Any]:
    queries = workload.queries
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    dists: list[float] = []
    nprobes: list[float] = []
    survivors: list[float] = []
    pindex = workload.index

    def _run(fq):
        ids, mask, bitmap = workspace.evaluate(pindex, fq.predicate)
        if method_name in SCAN_METHODS:
            return method.search(fq.query, ids, k=k)
        if method_name in GRAPH_BUDGET_METHODS:
            method.install_predicate_index(pindex)
            method.bind_matches(ids, bitmap)
            return method.search(fq.query, k=k, predicate=None, selectivity_hint=fq.selectivity)
        return method.search(fq.query, mask, k=k)

    if queries:
        _run(queries[0])

    cut_counts = {"exact_floor": 0, "budget_cutover": 0, "graph_completed": 0}
    budget_ok = True
    for fq in queries:
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=k)
        (pred, _, stats), dt, cpu_dt = time_call_cpu(lambda fq=fq: _run(fq))
        if method_name in GRAPH_BUDGET_METHODS:
            cut_counts[method.last_cutover] = cut_counts.get(method.last_cutover, 0) + 1
            if method.last_cutover in ("budget_cutover", "graph_completed"):
                budget = method.work_budget(int(fq.matching_ids.size))
                if method.last_graph_dist_evals > budget:
                    budget_ok = False
        if method_name in IVF_METHODS:
            nprobes.append(float(method.last_stats.get("nprobe", 0)))
            survivors.append(float(method.last_stats.get("survivors", 0)))
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
        dists.append(float(stats.dist_evals))
    cell = _cell_metrics(recalls, lats, dists, cpus=cpus)
    cell["mean_selectivity"] = _mean([fq.selectivity for fq in queries])
    if method_name in GRAPH_BUDGET_METHODS:
        total = max(sum(cut_counts.values()), 1)
        cell["cutover"] = {key: cut_counts[key] / total for key in cut_counts}
        cell["cutover"]["budget_respected"] = budget_ok
        method.cutover.reset()
    if method_name in IVF_METHODS:
        cell["mean_nprobe"] = _mean(nprobes)
        cell["mean_survivors"] = _mean(survivors)
    return cell


class _IvfSidecarView:
    def __init__(self, engine: C99IvfEngine) -> None:
        # Persist one compact cluster-order SQ4 copy. FastScan 32-wide padding is a
        # RAM layout reconstructed at load; sparse tzcnt unpacks from those blocks.
        self.packed = np.concatenate(
            [
                np.ascontiguousarray(engine.centroids).reshape(-1).view(np.uint8),
                np.ascontiguousarray(engine.offsets).view(np.uint8),
                np.ascontiguousarray(engine.reorder_ids).view(np.uint8),
                np.ascontiguousarray(engine.sq4).reshape(-1),
            ]
        )
        self.vmin = None
        self.scale = None

    def nbytes(self) -> int:
        return int(self.packed.nbytes)


def _storage_block(engine: C99Engine, ivf: C99IvfEngine, methods, predicate_index) -> dict[str, Any]:
    sq4_fs = _SidecarView(_fastscan_packed(engine), engine.vmin, engine.scale)
    binary = _SidecarView(engine.binary)
    ivf_side = _IvfSidecarView(ivf)
    components = {
        "hnsw_graph": {
            "raw_bytes": serialize_hnsw_graph(engine, compressed=False),
            "compressed_bytes": serialize_hnsw_graph(engine, compressed=True),
        },
        "fp32_vectors": {
            "raw_bytes": serialize_fp32_vectors(engine.vectors, compressed=False),
            "compressed_bytes": serialize_fp32_vectors(engine.vectors, compressed=True),
        },
        "roaring_predicate_index": {
            "raw_bytes": serialize_predicate_index(predicate_index, compressed=False)
            if predicate_index is not None
            else 0,
            "compressed_bytes": serialize_predicate_index(predicate_index, compressed=True)
            if predicate_index is not None
            else 0,
        },
        "quant_sq4_fastscan_sidecar": {
            "raw_bytes": serialize_sidecar(sq4_fs, compressed=False),
            "compressed_bytes": serialize_sidecar(sq4_fs, compressed=True),
        },
        "quant_1bit_sidecar": {
            "raw_bytes": serialize_sidecar(binary, compressed=False),
            "compressed_bytes": serialize_sidecar(binary, compressed=True),
        },
        "mask_switched_ivf_index": {
            "raw_bytes": serialize_sidecar(ivf_side, compressed=False),
            "compressed_bytes": serialize_sidecar(ivf_side, compressed=True),
        },
    }
    names_for = {
        "ExactSIMD": ("fp32_vectors", "roaring_predicate_index"),
        "UpfrontQuantExactSIMD": (
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_1bit_sidecar",
        ),
        "UpfrontSQ4FastScan": (
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_sq4_fastscan_sidecar",
        ),
        "BudgetQuantHNSW": (
            "hnsw_graph",
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_1bit_sidecar",
        ),
        "MaskSwitchedIVF": (
            "fp32_vectors",
            "roaring_predicate_index",
            "mask_switched_ivf_index",
        ),
        "MaskSwitchedIVF-FixedNprobe": (
            "fp32_vectors",
            "roaring_predicate_index",
            "mask_switched_ivf_index",
        ),
        "MaskSwitchedIVF-AlwaysFastScan": (
            "fp32_vectors",
            "roaring_predicate_index",
            "mask_switched_ivf_index",
        ),
    }
    plain_raw = components["hnsw_graph"]["raw_bytes"] + components["fp32_vectors"]["raw_bytes"]
    plain_comp = (
        components["hnsw_graph"]["compressed_bytes"] + components["fp32_vectors"]["compressed_bytes"]
    )
    vec_raw = int(components["fp32_vectors"]["raw_bytes"])
    vec_comp = int(components["fp32_vectors"]["compressed_bytes"])
    by_method = {}
    for method in methods:
        names = names_for.get(method, ("fp32_vectors", "roaring_predicate_index"))
        raw = int(sum(components[n]["raw_bytes"] for n in names))
        comp = int(sum(components[n]["compressed_bytes"] for n in names))
        by_method[method] = {
            "components": list(names),
            "raw_bytes": raw,
            "compressed_bytes": comp,
            "ratio_vs_plain_hnsw_raw": raw / max(plain_raw, 1),
            "ratio_vs_plain_hnsw_compressed": comp / max(plain_comp, 1),
            "ratio_vs_fp32_raw": raw / max(vec_raw, 1),
            "ratio_vs_fp32_compressed": comp / max(vec_comp, 1),
        }
    return {
        "components": components,
        "by_method": by_method,
        "plain_hnsw_raw_bytes": int(plain_raw),
        "plain_hnsw_compressed_bytes": int(plain_comp),
        "fp32_raw_bytes": vec_raw,
        "fp32_compressed_bytes": vec_comp,
    }


def _ram_block(engine: C99Engine, ivf: C99IvfEngine, methods: dict[str, Any], last_workload) -> dict[str, Any]:
    graph = int(engine.graph_nbytes())
    vectors = int(engine.vectors.nbytes)
    both = graph + vectors
    binary_bytes = int(engine.binary_nbytes())
    fs_bytes = int(engine.sq4_fastscan_nbytes())
    ivf_bytes = int(ivf.index_nbytes())
    pred_bytes = int(last_workload.index.nbytes()) if last_workload is not None else 0
    extras = {
        "ExactSIMD": 0,
        "UpfrontQuantExactSIMD": binary_bytes,
        "UpfrontSQ4FastScan": fs_bytes,
        "BudgetQuantHNSW": graph + binary_bytes,
        "MaskSwitchedIVF": ivf_bytes,
        "MaskSwitchedIVF-FixedNprobe": ivf_bytes,
        "MaskSwitchedIVF-AlwaysFastScan": ivf_bytes,
    }
    by_method = {}
    for name in methods:
        extra = extras.get(name, 0)
        nbytes = vectors + extra + pred_bytes
        by_method[name] = {
            "bytes": nbytes,
            "ratio": nbytes / max(graph, 1),
            "ratio_graph_vectors": nbytes / max(both, 1),
        }
    return {
        "plain_hnsw_bytes": graph,
        "fp32_vector_bytes": vectors,
        "graph_plus_vectors_bytes": both,
        "sidecar_bytes": binary_bytes,
        "sq4_fastscan_bytes": fs_bytes,
        "ivf_bytes": ivf_bytes,
        "predicate_index_bytes": pred_bytes,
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
                "p95_ms": _avg_metric(block, method, "p95_ms"),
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
    vs_fast = 0
    beat_fast = 0
    vs_budget = 0
    beat_budget = 0
    cells = 0
    recall_miss = 0
    worst_recall = 1.0
    speedup_2x = 0
    speedup_5x = 0
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                cell_block = block["cells"][ptype][regime][str(sel)]
                cells += 1
                ours = cell_block[method]
                worst_recall = min(worst_recall, float(ours["recall"]))
                if ours["recall"] < 0.98:
                    recall_miss += 1
                exact_p50 = cell_block["ExactSIMD"]["p50_ms"]
                if ours["p50_ms"] > exact_p50 + 1e-9:
                    vs_exact += 1
                else:
                    beat_exact += 1
                if exact_p50 > 0 and ours["p50_ms"] * 2.0 <= exact_p50 + 1e-9:
                    speedup_2x += 1
                if exact_p50 > 0 and ours["p50_ms"] * 5.0 <= exact_p50 + 1e-9:
                    speedup_5x += 1
                if ours["p50_ms"] > cell_block["UpfrontSQ4FastScan"]["p50_ms"] + 1e-9:
                    vs_fast += 1
                else:
                    beat_fast += 1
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
        "slower_than_fastscan_p50": vs_fast,
        "faster_or_eq_fastscan_p50": beat_fast,
        "slower_than_budget_p50": vs_budget,
        "faster_or_eq_budget_p50": beat_budget,
        "speedup_ge_2x_vs_exact": speedup_2x,
        "speedup_ge_5x_vs_exact": speedup_5x,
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
    rerank_k: int = 4000,
    yield_budget: int = 8000,
    theta: float = 0.125,
    source_meta: dict[str, Any] | None = None,
    methods: tuple[str, ...] = V10_METHODS,
) -> dict[str, Any]:
    n_vectors = int(dataset.n)
    dim = int(dataset.dim)
    if exact_scan_threshold is None:
        exact_scan_threshold = default_exact_scan_threshold(n_vectors)

    engine = C99Engine(
        dataset.vectors,
        m=m,
        ef_construction=ef_construction,
        seed=seed,
        build_graph=True,
    )
    ivf = C99IvfEngine(dataset.vectors, seed=seed)
    build_s = float(engine.build_wall_s)
    build_cpu_s = float(engine.build_cpu_s)
    sidecar_s = float(engine.sidecar_build_wall_s)
    sidecar_cpu_s = float(engine.sidecar_build_cpu_s)
    unfiltered = _measure_unfiltered(engine, dataset.queries, ef_search, k)

    exact = C99ExactSIMD(engine)
    fastscan = C99UpfrontSQ4FastScan(engine, rerank_k=rerank_k)
    budget = make_c99_budget_quant(
        engine,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        rerank_k=rerank_k,
    )
    ivf_main = make_mask_switched(
        ivf, rerank_k=rerank_k, yield_budget=yield_budget, theta=theta
    )
    ivf_fixed = make_mask_switched_fixed_nprobe(ivf, rerank_k=rerank_k, theta=theta)
    ivf_dense = make_mask_switched_always_fastscan(
        ivf, rerank_k=rerank_k, yield_budget=yield_budget, theta=theta
    )
    method_objs = {
        "ExactSIMD": exact,
        "UpfrontSQ4FastScan": fastscan,
        "BudgetQuantHNSW": budget,
        "MaskSwitchedIVF": ivf_main,
        "MaskSwitchedIVF-FixedNprobe": ivf_fixed,
        "MaskSwitchedIVF-AlwaysFastScan": ivf_dense,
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
                budget.install_predicate_index(wl.index)
                cells[ptype][regime][str(sel)] = {}
                for name in methods:
                    cells[ptype][regime][str(sel)][name] = _eval_method(
                        name, method_objs[name], exact, wl, k, workspace
                    )
                print(
                    f"[{dataset_name} N={n_vectors}] {ptype}/{regime}/s={sel:.4f} done",
                    flush=True,
                )

    ram = _ram_block(engine, ivf, {n: method_objs[n] for n in methods}, last_workload)
    storage = _storage_block(
        engine, ivf, methods, last_workload.index if last_workload is not None else None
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
            "ivf_build_wall_s": float(ivf.build_wall_s),
            "ivf_build_cpu_s": float(ivf.build_cpu_s),
            "ivf_k_clusters": int(ivf.k_clusters),
            "ivf_sample_n": int(ivf.sample_n),
            "yield_budget": int(yield_budget),
            "theta": float(theta),
            "exact_scan_threshold": exact_scan_threshold,
            "unfiltered_recall": unfiltered,
            "timing_boundary": TIMING_BOUNDARY,
            "rerank_k": rerank_k,
            "r_hw": float(budget.r_hw),
            "alpha_lat": float(budget.alpha_lat),
            "compiled": True,
            "c99_compile_seconds": compile_seconds(),
            "c99_compile_flags": compile_flags(),
            "isa": isa_report(),
            "source": source_meta or {},
        },
        "methods": list(methods),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": cells,
        "ram": ram,
        "storage": storage,
    }
    block["pareto"] = _pareto_rows(block)
    block["win_loss"] = {method: _win_loss(block, method) for method in methods}
    engine.close()
    ivf.close()
    return block


def run_million_crossover(
    n_vectors: int = 1_000_000,
    dim: int = 128,
    n_queries: int = 30,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 128,
    ef_search: int = 100,
    seed: int = 0,
    selectivities: tuple[float, ...] = PROBE_SELECTIVITIES,
    regimes: tuple[str, ...] = PROBE_REGIMES,
    rerank_k: int = 4000,
    yield_budget: int = 4000,
    theta: float = 0.125,
    predicate_type: str = "equality",
) -> dict[str, Any]:
    t0 = time.perf_counter()
    cpu0 = time.process_time()
    dataset = generate_hard_intrinsic_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    gen_wall = time.perf_counter() - t0
    gen_cpu = time.process_time() - cpu0
    block = run_predicate_suite(
        dataset,
        dataset_name="hard_intrinsic",
        n_queries=n_queries,
        k=k,
        m=m,
        ef_construction=ef_construction,
        ef_search=ef_search,
        seed=seed,
        selectivities=selectivities,
        regimes=regimes,
        predicate_types=(predicate_type,),
        rerank_k=rerank_k,
        yield_budget=yield_budget,
        theta=theta,
        methods=MILLION_METHODS,
    )
    block["meta"]["generate_wall_s"] = gen_wall
    block["meta"]["generate_cpu_s"] = gen_cpu
    block["meta"]["hnsw_built"] = True
    block["meta"]["wall_seconds"] = time.perf_counter() - t0
    return block


def _iter_grid_cells(block: dict[str, Any]):
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                yield ptype, regime, sel, block["cells"][ptype][regime][str(sel)]


def _crossover_analysis(scaling: dict[str, Any], million: dict[str, Any] | None) -> dict[str, Any]:
    rows = []
    sources = []
    for n_key, block in scaling.get("by_n", {}).items():
        sources.append((int(n_key), block, "scaling"))
    if million is not None:
        sources.append((int(million["meta"]["n_vectors"]), million, "million"))
    for n_vectors, block, experiment in sources:
        for ptype, regime, sel, cell in _iter_grid_cells(block):
            ours = cell["MaskSwitchedIVF"]
            exact_p50 = cell["ExactSIMD"]["p50_ms"]
            fs = cell["UpfrontSQ4FastScan"]["p50_ms"]
            bq = cell["BudgetQuantHNSW"]["p50_ms"]
            fixed = cell["MaskSwitchedIVF-FixedNprobe"]
            dense = cell["MaskSwitchedIVF-AlwaysFastScan"]
            rows.append(
                {
                    "experiment": experiment,
                    "n_vectors": n_vectors,
                    "predicate_type": ptype,
                    "regime": regime,
                    "selectivity": sel,
                    "ivf_p50_ms": ours["p50_ms"],
                    "exact_p50_ms": exact_p50,
                    "fastscan_p50_ms": fs,
                    "budget_p50_ms": bq,
                    "fixed_p50_ms": fixed["p50_ms"],
                    "always_fastscan_p50_ms": dense["p50_ms"],
                    "ivf_recall": ours["recall"],
                    "fixed_recall": fixed["recall"],
                    "always_fastscan_recall": dense["recall"],
                    "ivf_beats_exact": ours["p50_ms"] + 1e-9 < exact_p50,
                    "ivf_beats_fastscan": ours["p50_ms"] + 1e-9 < fs,
                    "ivf_beats_budget": ours["p50_ms"] + 1e-9 < bq,
                    "yield_beats_fixed": ours["p50_ms"] + 1e-9 < fixed["p50_ms"]
                    or ours["recall"] > fixed["recall"] + 1e-9,
                    "switch_beats_always_fastscan": ours["p50_ms"] + 1e-9 < dense["p50_ms"],
                    "speedup_vs_exact": exact_p50 / max(ours["p50_ms"], 1e-12),
                }
            )
    million_rows = [r for r in rows if r["experiment"] == "million"]
    million_mid = [
        r
        for r in million_rows
        if float(r["selectivity"]) in (0.05, 0.10, 0.25) and r["ivf_recall"] >= 0.98
    ]
    low_sel = [r for r in rows if float(r["selectivity"]) in (0.01, 0.05)]
    return {
        "n_cells": len(rows),
        "ivf_win_vs_exact": sum(1 for r in rows if r["ivf_beats_exact"]),
        "ivf_win_vs_fastscan": sum(1 for r in rows if r["ivf_beats_fastscan"]),
        "ivf_win_vs_budget": sum(1 for r in rows if r["ivf_beats_budget"]),
        "switch_win_vs_always_fastscan": sum(1 for r in rows if r["switch_beats_always_fastscan"]),
        "yield_win_vs_fixed": sum(1 for r in rows if r["yield_beats_fixed"]),
        "million_cells": len(million_rows),
        "million_ivf_beats_exact": sum(1 for r in million_rows if r["ivf_beats_exact"]),
        "million_ivf_beats_fastscan": sum(1 for r in million_rows if r["ivf_beats_fastscan"]),
        "million_ivf_beats_budget": sum(1 for r in million_rows if r["ivf_beats_budget"]),
        "million_mid_recall_ok": len(million_mid),
        "million_mid_speedup_ge_2x": sum(1 for r in million_mid if r["speedup_vs_exact"] >= 2.0),
        "million_mid_speedup_ge_5x": sum(1 for r in million_mid if r["speedup_vs_exact"] >= 5.0),
        "low_sel_switch_beats_always_fastscan": sum(
            1 for r in low_sel if r["switch_beats_always_fastscan"]
        ),
        "low_sel_cells": len(low_sel),
        "cells": rows,
    }


def _pareto_optima(block: dict[str, Any]) -> dict[str, Any]:
    rows = block["pareto"]
    best_recall = max(rows, key=lambda r: (r["recall"], -r["p50_ms"]))
    best_min = max(rows, key=lambda r: (r["min_recall"], -r["p50_ms"]))
    best_p50 = min(rows, key=lambda r: (r["p50_ms"], -r["recall"]))
    recall_ok = [r for r in rows if r["min_recall"] >= 0.98]
    best_p50_recall_ok = min(recall_ok, key=lambda r: r["p50_ms"]) if recall_ok else None
    return {
        "best_macro_recall": best_recall["method"],
        "best_min_recall": best_min["method"],
        "best_p50": best_p50["method"],
        "best_p50_with_min_recall_098": None
        if best_p50_recall_ok is None
        else best_p50_recall_ok["method"],
    }


def _honest_verdict(
    scaling: dict[str, Any],
    real: dict[str, Any] | None,
    million: dict[str, Any] | None,
    crossover: dict[str, Any],
) -> list[str]:
    lines = []
    for n_key, block in scaling.get("by_n", {}).items():
        parts = []
        for method in block["methods"]:
            row = next(r for r in block["pareto"] if r["method"] == method)
            parts.append(
                f"{method} Recall@10={row['recall']:.3f} (min {row['min_recall']:.3f}) "
                f"p50={row['p50_ms']:.3f} ms p95={row['p95_ms']:.3f} ms "
                f"CPU p50={row['cpu_p50_ms']:.3f} ms"
            )
        lines.append(f"hard_intrinsic N={n_key}: " + "; ".join(parts) + ".")
        meta = block["meta"]
        lines.append(
            f"N={n_key} HNSW build {meta['build_wall_s']:.2f}s; "
            f"MaskSwitched-IVF build {meta['ivf_build_wall_s']:.2f}s "
            f"(K={meta['ivf_k_clusters']})."
        )
        wl = block["win_loss"]["MaskSwitchedIVF"]
        lines.append(
            f"N={n_key} MaskSwitchedIVF: {wl['recall_below_098']}/{wl['cells']} cells below 0.98 "
            f"recall (worst {wl['worst_recall']:.3f}); ≤ ExactSIMD p50 in "
            f"{wl['faster_or_eq_exact_p50']}/{wl['cells']} cells; "
            f"≥2× ExactSIMD in {wl['speedup_ge_2x_vs_exact']}/{wl['cells']} cells."
        )
        opt = _pareto_optima(block)
        lines.append(
            f"N={n_key} Pareto: fastest p50={opt['best_p50']}; "
            f"fastest p50 with min cell >=0.98={opt['best_p50_with_min_recall_098']}."
        )
    if real is not None:
        parts = []
        for method in real["methods"]:
            row = next(r for r in real["pareto"] if r["method"] == method)
            wl = real["win_loss"][method]
            parts.append(
                f"{method} Recall@10={row['recall']:.3f} (min {row['min_recall']:.3f}, "
                f"{wl['recall_below_098']}/{wl['cells']} <0.98) p50={row['p50_ms']:.3f} ms"
            )
        lines.append("glove-100-angular: " + "; ".join(parts) + ".")
    if million is not None:
        bits = []
        for ptype, regime, sel, cell in _iter_grid_cells(million):
            chunk = [f"{regime}/s={float(sel):.2f}"]
            for method in million["methods"]:
                row = cell[method]
                extra = ""
                if method.startswith("MaskSwitched"):
                    extra = f" nprobe={row.get('mean_nprobe', 0.0):.1f}"
                chunk.append(
                    f"{method} R={row['recall']:.3f} p50={row['p50_ms']:.3f} "
                    f"CPU={row.get('cpu_p50_ms', 0.0):.3f}{extra}"
                )
            bits.append(" ".join(chunk))
        meta = million["meta"]
        lines.append(
            f"1M compiled crossover N={meta['n_vectors']} D={meta['dim']} "
            f"HNSW build {meta['build_wall_s']:.2f}s IVF build {meta['ivf_build_wall_s']:.2f}s "
            f"K={meta['ivf_k_clusters']} yield_budget={meta['yield_budget']}."
        )
        lines.append("1M cells: " + " | ".join(bits) + ".")
        lines.append(
            f"1M MaskSwitchedIVF beat ExactSIMD p50 in "
            f"{crossover.get('million_ivf_beats_exact', 0)}/"
            f"{crossover.get('million_cells', 0)} cells; "
            f"beat UpfrontSQ4FastScan in "
            f"{crossover.get('million_ivf_beats_fastscan', 0)}/"
            f"{crossover.get('million_cells', 0)}; "
            f"beat BudgetQuantHNSW in "
            f"{crossover.get('million_ivf_beats_budget', 0)}/"
            f"{crossover.get('million_cells', 0)}."
        )
        lines.append(
            f"1M 5%–25% cells with Recall@10>=0.98: "
            f"{crossover.get('million_mid_recall_ok', 0)}; "
            f">=2× ExactSIMD in {crossover.get('million_mid_speedup_ge_2x', 0)}; "
            f">=5× in {crossover.get('million_mid_speedup_ge_5x', 0)}."
        )
        lines.append(
            f"Density-switch beat always-FastScan p50 in "
            f"{crossover.get('switch_win_vs_always_fastscan', 0)}/"
            f"{crossover.get('n_cells', 0)} cells; "
            f"at 1%–5% in {crossover.get('low_sel_switch_beats_always_fastscan', 0)}/"
            f"{crossover.get('low_sel_cells', 0)} cells."
        )
    return lines


def run_v10_benchmark(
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
    rerank_k: int = 4000,
    yield_budget: int = 8000,
    theta: float = 0.125,
    run_real: bool = True,
    run_million: bool = True,
    million_n: int = 1_000_000,
    million_dim: int = 128,
    million_queries: int = 30,
    million_ef_construction: int = 128,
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
            rerank_k=rerank_k,
            yield_budget=yield_budget,
            theta=theta,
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
                rerank_k=rerank_k,
                yield_budget=yield_budget,
                theta=theta,
                source_meta=real_meta,
            )
        except Exception as exc:  # noqa: BLE001 — record the failure honestly
            real_meta = {
                "attempted": True,
                "ok": False,
                "error": f"{type(exc).__name__}: {exc}",
            }
            print(f"[real] download/load failed: {real_meta['error']}", flush=True)

    million = None
    if run_million:
        million = run_million_crossover(
            n_vectors=million_n,
            dim=million_dim,
            n_queries=million_queries,
            k=k,
            m=m,
            ef_construction=million_ef_construction,
            ef_search=ef_search,
            seed=seed,
            rerank_k=rerank_k,
            yield_budget=yield_budget,
            theta=theta,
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
    crossover = _crossover_analysis(scaling, million)
    wall = time.perf_counter() - t0
    verdict = _honest_verdict(scaling, real_block, million, crossover)
    hard_50k = by_n.get(str(scale_ns[0])) or next(iter(by_n.values()))
    datasets = {"hard_intrinsic": hard_50k}
    if real_block is not None:
        datasets[str(real_block["meta"]["dataset"])] = real_block
    build_total = float(sum(float(b["meta"]["build_seconds"]) for b in by_n.values()))
    ivf_build_total = float(sum(float(b["meta"]["ivf_build_wall_s"]) for b in by_n.values()))
    if real_block is not None:
        build_total += float(real_block["meta"]["build_seconds"])
        ivf_build_total += float(real_block["meta"]["ivf_build_wall_s"])
    if million is not None:
        build_total += float(million["meta"]["build_seconds"])
        ivf_build_total += float(million["meta"]["ivf_build_wall_s"])
    return {
        "meta": {
            "version": "v10",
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
            "ivf_build_seconds": ivf_build_total,
            "timing_boundary": TIMING_BOUNDARY,
            "rerank_k": rerank_k,
            "yield_budget": yield_budget,
            "theta": theta,
            "methods": list(V10_METHODS),
            "real_embedding": real_meta,
            "million_n": million_n if run_million else 0,
            "million_dim": million_dim if run_million else 0,
            "compiled": True,
            "c99_compile_flags": compile_flags(),
            "isa": isa_report(),
            "cpu_model": cpu_model(),
            "cpu_simd": cpu_simd_flags().get("simd"),
        },
        "datasets": datasets,
        "hard_intrinsic": hard_50k,
        "scaling_curve": scaling,
        "real_public": real_block,
        "million_crossover": million,
        "crossover": crossover,
        "verdict": verdict,
        "methods": list(V10_METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": hard_50k["cells"],
        "ram": hard_50k["ram"],
        "pareto": hard_50k["pareto"],
    }


__all__ = [
    "GRAPH_BUDGET_METHODS",
    "IVF_METHODS",
    "MILLION_METHODS",
    "PROBE_REGIMES",
    "PROBE_SELECTIVITIES",
    "SCALE_NS",
    "SCAN_METHODS",
    "V10_METHODS",
    "run_million_crossover",
    "run_predicate_suite",
    "run_v10_benchmark",
]
