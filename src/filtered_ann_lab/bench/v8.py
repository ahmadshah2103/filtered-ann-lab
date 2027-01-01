"""v8 experiments: compiled C99 kernels, SQ4, and a real 1M graph crossover."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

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
from filtered_ann_lab.c_kernels.loader import C99Engine, compile_flags, compile_seconds
from filtered_ann_lab.index.c99_methods import (
    C99BitsetHNSW,
    C99ExactSIMD,
    C99UpfrontQuantExactSIMD,
    C99UpfrontSQ4ExactSIMD,
    make_c99_budget_quant,
    make_c99_budget_sq4,
)
from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_predicate_workload,
)
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES
from filtered_ann_lab.workloads.real_embeddings import try_load_public_embeddings
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset

V8_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4ExactSIMD",
    "BudgetQuantHNSW",
    "BudgetSQ4HNSW",
    "BitsetHNSW",
)
GRAPH_BUDGET_METHODS: tuple[str, ...] = ("BudgetQuantHNSW", "BudgetSQ4HNSW")
SCALE_NS: tuple[int, ...] = (50_000, 100_000, 200_000)
PROBE_SELECTIVITIES: tuple[float, ...] = (0.01, 0.05, 0.10, 0.25)
PROBE_REGIMES: tuple[str, ...] = ("uncorrelated", "adversarial")
MILLION_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4ExactSIMD",
    "BudgetQuantHNSW",
    "BudgetSQ4HNSW",
)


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
        if method_name in ("ExactSIMD", "UpfrontQuantExactSIMD", "UpfrontSQ4ExactSIMD"):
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


def _measure_unfiltered(engine: C99Engine, queries, ef_search: int, k: int) -> float:
    exact = C99ExactSIMD(engine)
    recalls = []
    ids = np.arange(engine.n, dtype=np.int32)
    take = min(len(queries), 50)
    for i in range(take):
        truth, _, _ = exact.search(queries[i], ids, k=k)
        pred, _, _, _ = engine.unfiltered_search(queries[i], ef=ef_search, k=k)
        recalls.append(recall_at_k(pred, truth, k=k))
    return _mean(recalls)


class _SidecarView:
    def __init__(self, packed, vmin=None, scale=None) -> None:
        self.packed = packed
        self.vmin = vmin
        self.scale = scale

    def nbytes(self) -> int:
        total = int(self.packed.nbytes)
        if self.vmin is not None:
            total += int(self.vmin.nbytes + self.scale.nbytes)
        return total


def _storage_block(engine: C99Engine, methods, predicate_index) -> dict[str, Any]:
    binary = _SidecarView(engine.binary)
    sq4 = _SidecarView(engine.sq4, engine.vmin, engine.scale)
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
        "quant_1bit_sidecar": {
            "raw_bytes": serialize_sidecar(binary, compressed=False),
            "compressed_bytes": serialize_sidecar(binary, compressed=True),
        },
        "quant_sq4_sidecar": {
            "raw_bytes": serialize_sidecar(sq4, compressed=False),
            "compressed_bytes": serialize_sidecar(sq4, compressed=True),
        },
    }
    names_for = {
        "ExactSIMD": ("fp32_vectors", "roaring_predicate_index"),
        "UpfrontQuantExactSIMD": (
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_1bit_sidecar",
        ),
        "UpfrontSQ4ExactSIMD": (
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_sq4_sidecar",
        ),
        "BudgetQuantHNSW": (
            "hnsw_graph",
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_1bit_sidecar",
        ),
        "BudgetSQ4HNSW": (
            "hnsw_graph",
            "fp32_vectors",
            "roaring_predicate_index",
            "quant_sq4_sidecar",
        ),
        "BitsetHNSW": ("hnsw_graph", "fp32_vectors", "roaring_predicate_index"),
    }
    plain_raw = components["hnsw_graph"]["raw_bytes"] + components["fp32_vectors"]["raw_bytes"]
    plain_comp = (
        components["hnsw_graph"]["compressed_bytes"] + components["fp32_vectors"]["compressed_bytes"]
    )
    vec_raw = int(components["fp32_vectors"]["raw_bytes"])
    vec_comp = int(components["fp32_vectors"]["compressed_bytes"])
    by_method = {}
    for method in methods:
        names = names_for[method]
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


def _ram_block(engine: C99Engine, methods: dict[str, Any], last_workload) -> dict[str, Any]:
    graph = int(engine.graph_nbytes())
    vectors = int(engine.vectors.nbytes)
    both = graph + vectors
    binary_bytes = int(engine.binary_nbytes())
    sq4_bytes = int(engine.sq4_nbytes())
    pred_bytes = int(last_workload.index.nbytes()) if last_workload is not None else 0
    extras = {
        "ExactSIMD": 0,
        "UpfrontQuantExactSIMD": binary_bytes,
        "UpfrontSQ4ExactSIMD": sq4_bytes,
        "BudgetQuantHNSW": graph + binary_bytes,
        "BudgetSQ4HNSW": graph + sq4_bytes,
        "BitsetHNSW": graph,
    }
    by_method = {}
    for name in methods:
        extra = extras[name]
        if name in ("ExactSIMD", "UpfrontQuantExactSIMD", "UpfrontSQ4ExactSIMD"):
            nbytes = vectors + extra + pred_bytes
            ratio = nbytes / max(graph, 1)
            ratio_gv = nbytes / max(both, 1)
        else:
            nbytes = vectors + extra + pred_bytes
            ratio = (extra + pred_bytes) / max(graph, 1)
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
        "sidecar_bytes": binary_bytes,
        "sq4_bytes": sq4_bytes,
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
    vs_sq4 = 0
    beat_sq4 = 0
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
                if ours["p50_ms"] > cell_block["UpfrontQuantExactSIMD"]["p50_ms"] + 1e-9:
                    vs_upfront += 1
                else:
                    beat_upfront += 1
                if ours["p50_ms"] > cell_block["UpfrontSQ4ExactSIMD"]["p50_ms"] + 1e-9:
                    vs_sq4 += 1
                else:
                    beat_sq4 += 1
    return {
        "cells": cells,
        "recall_below_098": recall_miss,
        "worst_recall": worst_recall,
        "slower_than_exact_p50": vs_exact,
        "faster_or_eq_exact_p50": beat_exact,
        "slower_than_upfront_p50": vs_upfront,
        "faster_or_eq_upfront_p50": beat_upfront,
        "slower_than_sq4_p50": vs_sq4,
        "faster_or_eq_sq4_p50": beat_sq4,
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
    source_meta: dict[str, Any] | None = None,
    methods: tuple[str, ...] = V8_METHODS,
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
    build_s = float(engine.build_wall_s)
    build_cpu_s = float(engine.build_cpu_s)
    sidecar_s = 0.0
    unfiltered = _measure_unfiltered(engine, dataset.queries, ef_search, k)

    exact = C99ExactSIMD(engine)
    upfront = C99UpfrontQuantExactSIMD(engine, rerank_k=rerank_k)
    sq4 = C99UpfrontSQ4ExactSIMD(engine, rerank_k=rerank_k)
    budget = make_c99_budget_quant(
        engine,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        rerank_k=rerank_k,
    )
    budget_sq4 = make_c99_budget_sq4(
        engine,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        rerank_k=rerank_k,
        calibrate_budget=False,
    )
    budget_sq4.r_hw = budget.r_hw
    budget_sq4.alpha_lat = budget.alpha_lat
    budget_sq4.work_budget_alpha = budget.work_budget_alpha
    bitset = C99BitsetHNSW(engine, ef_search=ef_search)
    method_objs = {
        "ExactSIMD": exact,
        "UpfrontQuantExactSIMD": upfront,
        "UpfrontSQ4ExactSIMD": sq4,
        "BudgetQuantHNSW": budget,
        "BudgetSQ4HNSW": budget_sq4,
        "BitsetHNSW": bitset,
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
                for method in (budget, budget_sq4):
                    method.install_predicate_index(wl.index)
                cells[ptype][regime][str(sel)] = {}
                for name in methods:
                    cells[ptype][regime][str(sel)][name] = _eval_method(
                        name, method_objs[name], exact, wl, k, workspace
                    )
                print(
                    f"[{dataset_name} N={n_vectors}] {ptype}/{regime}/s={sel:.4f} done",
                    flush=True,
                )

    ram = _ram_block(engine, {n: method_objs[n] for n in methods}, last_workload)
    storage = _storage_block(
        engine, methods, last_workload.index if last_workload is not None else None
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
            "sidecar_build_cpu_s": sidecar_s,
            "exact_scan_threshold": exact_scan_threshold,
            "unfiltered_recall": unfiltered,
            "timing_boundary": TIMING_BOUNDARY,
            "rerank_k": rerank_k,
            "r_hw": float(budget.r_hw),
            "alpha_lat": float(budget.alpha_lat),
            "compiled": True,
            "c99_compile_seconds": compile_seconds(),
            "c99_compile_flags": compile_flags(),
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
    predicate_type: str = "equality",
) -> dict[str, Any]:
    """Real 1M compiled crossover: build HNSW and compare scan vs budget graph."""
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
        floor = default_exact_scan_threshold(n_vectors)
        for ptype, regime, sel, cell in _iter_grid_cells(block):
            up = cell["UpfrontQuantExactSIMD"]["p50_ms"]
            sq = cell["UpfrontSQ4ExactSIMD"]["p50_ms"]
            bq = cell["BudgetQuantHNSW"]["p50_ms"]
            bs = cell["BudgetSQ4HNSW"]["p50_ms"]
            above = float(sel) * n_vectors > floor
            rows.append(
                {
                    "experiment": experiment,
                    "n_vectors": n_vectors,
                    "predicate_type": ptype,
                    "regime": regime,
                    "selectivity": sel,
                    "above_floor": above,
                    "upfront_p50_ms": up,
                    "sq4_p50_ms": sq,
                    "budget_p50_ms": bq,
                    "budget_sq4_p50_ms": bs,
                    "budget_beats_upfront": bq + 1e-9 < up,
                    "budget_beats_sq4": bq + 1e-9 < sq,
                    "budget_sq4_beats_upfront": bs + 1e-9 < up,
                    "budget_sq4_beats_sq4": bs + 1e-9 < sq,
                    "budget_recall": cell["BudgetQuantHNSW"]["recall"],
                    "budget_sq4_recall": cell["BudgetSQ4HNSW"]["recall"],
                    "upfront_recall": cell["UpfrontQuantExactSIMD"]["recall"],
                    "sq4_recall": cell["UpfrontSQ4ExactSIMD"]["recall"],
                }
            )
    above = [r for r in rows if r["above_floor"]]
    first_budget = next((r for r in above if r["budget_beats_upfront"]), None)
    first_budget_sq4 = next((r for r in above if r["budget_sq4_beats_sq4"]), None)
    million_rows = [r for r in rows if r["experiment"] == "million"]
    return {
        "n_cells": len(rows),
        "above_floor_cells": len(above),
        "budget_win_vs_upfront": sum(1 for r in rows if r["budget_beats_upfront"]),
        "budget_win_vs_sq4": sum(1 for r in rows if r["budget_beats_sq4"]),
        "budget_sq4_win_vs_upfront": sum(1 for r in rows if r["budget_sq4_beats_upfront"]),
        "budget_sq4_win_vs_sq4": sum(1 for r in rows if r["budget_sq4_beats_sq4"]),
        "budget_win_vs_upfront_above_floor": sum(1 for r in above if r["budget_beats_upfront"]),
        "budget_win_vs_sq4_above_floor": sum(1 for r in above if r["budget_beats_sq4"]),
        "first_budget_win_vs_upfront": first_budget,
        "first_budget_sq4_win_vs_sq4": first_budget_sq4,
        "graph_beats_scan_above_floor": any(
            r["budget_beats_upfront"] or r["budget_sq4_beats_sq4"] for r in above
        ),
        "million_budget_beats_upfront": sum(1 for r in million_rows if r["budget_beats_upfront"]),
        "million_budget_beats_sq4": sum(1 for r in million_rows if r["budget_beats_sq4"]),
        "million_cells": len(million_rows),
        "cells": rows,
    }


def _pareto_optima(block: dict[str, Any]) -> dict[str, Any]:
    rows = block["pareto"]
    best_recall = max(rows, key=lambda r: (r["recall"], -r["p50_ms"]))
    best_min = max(rows, key=lambda r: (r["min_recall"], -r["p50_ms"]))
    best_p50 = min(rows, key=lambda r: (r["p50_ms"], -r["recall"]))
    best_p99 = min(rows, key=lambda r: (r["p99_ms"], -r["recall"]))
    recall_ok = [r for r in rows if r["min_recall"] >= 0.98]
    best_p50_recall_ok = min(recall_ok, key=lambda r: r["p50_ms"]) if recall_ok else None
    return {
        "best_macro_recall": best_recall["method"],
        "best_min_recall": best_min["method"],
        "best_p50": best_p50["method"],
        "best_p99": best_p99["method"],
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
                f"p50={row['p50_ms']:.3f} ms p99={row['p99_ms']:.3f} ms "
                f"CPU p50={row['cpu_p50_ms']:.3f} ms"
            )
        lines.append(f"hard_intrinsic N={n_key}: " + "; ".join(parts) + ".")
        for method in block["methods"]:
            if method == "ExactSIMD":
                continue
            wl = block["win_loss"][method]
            lines.append(
                f"N={n_key} {method}: {wl['recall_below_098']}/{wl['cells']} cells below 0.98 "
                f"recall (worst {wl['worst_recall']:.3f}); ≤ ExactSIMD p50 in "
                f"{wl['faster_or_eq_exact_p50']}/{wl['cells']} cells; "
                f"≤ UpfrontQuantExactSIMD p50 in {wl['faster_or_eq_upfront_p50']}/{wl['cells']} cells; "
                f"≤ UpfrontSQ4ExactSIMD p50 in {wl['faster_or_eq_sq4_p50']}/{wl['cells']} cells."
            )
        opt = _pareto_optima(block)
        lines.append(
            f"N={n_key} Pareto: fastest p50={opt['best_p50']}; "
            f"best min-recall={opt['best_min_recall']}; "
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
        opt = _pareto_optima(real)
        lines.append(
            f"GloVe Pareto: fastest p50={opt['best_p50']}; "
            f"fastest p50 with min cell >=0.98={opt['best_p50_with_min_recall_098']}."
        )
    if million is not None:
        bits = []
        for ptype, regime, sel, cell in _iter_grid_cells(million):
            chunk = [f"{regime}/s={float(sel):.2f}"]
            for method in million["methods"]:
                row = cell[method]
                chunk.append(
                    f"{method} R={row['recall']:.3f} p50={row['p50_ms']:.3f} "
                    f"CPU={row.get('cpu_p50_ms', 0.0):.3f}"
                )
            bits.append(" ".join(chunk))
        meta = million["meta"]
        lines.append(
            f"1M compiled crossover N={meta['n_vectors']} D={meta['dim']} M={meta['m']} "
            f"efC={meta['ef_construction']} efS={meta['ef_search']} "
            f"build wall/CPU={meta['build_wall_s']:.2f}/{meta['build_cpu_s']:.2f}s "
            f"RAM graph={million['ram']['plain_hnsw_bytes']} "
            f"FP32={million['ram']['fp32_vector_bytes']}."
        )
        lines.append("1M cells: " + " | ".join(bits) + ".")
        lines.append(
            f"1M BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
            f"{crossover.get('million_budget_beats_upfront', 0)}/"
            f"{crossover.get('million_cells', 0)} cells; "
            f"beat UpfrontSQ4ExactSIMD p50 in "
            f"{crossover.get('million_budget_beats_sq4', 0)}/"
            f"{crossover.get('million_cells', 0)} cells."
        )
    lines.append(
        f"Above-floor compiled crossover: BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
        f"{crossover.get('budget_win_vs_upfront_above_floor', 0)}/"
        f"{crossover.get('above_floor_cells', 0)} cells; "
        f"beat UpfrontSQ4ExactSIMD in "
        f"{crossover.get('budget_win_vs_sq4_above_floor', 0)}/"
        f"{crossover.get('above_floor_cells', 0)} cells."
    )
    if not crossover.get("graph_beats_scan_above_floor"):
        lines.append(
            "Honest compiled verdict: once |A| leaves the exact-scan floor, compiled graph "
            "traversal has not overtaken compiled 1-bit or 4-bit scans on p50. Scan methods "
            "can still miss the 0.98 recall floor; BudgetQuant/BudgetSQ4 residual fill is "
            "the recall backstop when those holes appear."
        )
    else:
        first = crossover.get("first_budget_win_vs_upfront") or crossover.get(
            "first_budget_sq4_win_vs_sq4"
        )
        lines.append(
            f"Honest compiled verdict: above the exact-scan floor, a compiled graph method "
            f"first beats a compiled scan at N={first['n_vectors']} "
            f"{first['predicate_type']}/{first['regime']}/s={first['selectivity']}."
        )
    return lines


def run_v8_benchmark(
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
    if real_block is not None:
        build_total += float(real_block["meta"]["build_seconds"])
    if million is not None:
        build_total += float(million["meta"]["build_seconds"])
    return {
        "meta": {
            "version": "v8",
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
            "rerank_k": rerank_k,
            "methods": list(V8_METHODS),
            "real_embedding": real_meta,
            "million_n": million_n if run_million else 0,
            "million_dim": million_dim if run_million else 0,
            "compiled": True,
            "c99_compile_flags": compile_flags(),
        },
        "datasets": datasets,
        "hard_intrinsic": hard_50k,
        "scaling_curve": scaling,
        "real_public": real_block,
        "million_crossover": million,
        "crossover": crossover,
        "verdict": verdict,
        "methods": list(V8_METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": hard_50k["cells"],
        "ram": hard_50k["ram"],
        "pareto": hard_50k["pareto"],
    }


__all__ = [
    "GRAPH_BUDGET_METHODS",
    "MILLION_METHODS",
    "PROBE_REGIMES",
    "PROBE_SELECTIVITIES",
    "SCALE_NS",
    "V8_METHODS",
    "run_million_crossover",
    "run_predicate_suite",
    "run_v8_benchmark",
]
