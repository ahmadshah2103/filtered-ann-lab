"""v6 experiments: Occam BudgetQuantHNSW ablation and real public embeddings."""

from __future__ import annotations

import time
from typing import Any

from filtered_ann_lab.bench.footprint import (
    cpu_percentiles_ms,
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
from filtered_ann_lab.index.atlas import AnchorAtlas
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.budget_quant import (
    make_atlas_budget_quant_method,
    make_budget_quant_method,
)
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.racorn import RACORN1
from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_predicate_workload,
)
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES
from filtered_ann_lab.workloads.real_embeddings import try_load_public_embeddings
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset

V6_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "BitsetHNSW",
    "RACORN1",
    "BudgetQuantHNSW",
    "AtlasBudgetQuantHNSW",
)

BUDGET_METHODS: tuple[str, ...] = ("BudgetQuantHNSW", "AtlasBudgetQuantHNSW")


def default_exact_scan_threshold(n_vectors: int) -> int:
    return int(min(8500, max(512, int(n_vectors * 0.17))))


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
    return method_name in BUDGET_METHODS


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


def _ram_block(index, methods: dict[str, Any], last_workload) -> dict[str, Any]:
    graph = int(index.graph_nbytes())
    vectors = int(index.vectors.nbytes)
    both = graph + vectors
    by_method: dict[str, dict[str, float | int]] = {}
    for name, method in methods.items():
        if name == "ExactSIMD":
            nbytes = vectors
            ratio = vectors / max(graph, 1)
            ratio_gv = vectors / max(both, 1)
        elif _is_budget(name):
            if last_workload is not None:
                method.install_predicate_index(last_workload.index)
            nbytes = int(method.index_nbytes()) + vectors
            extra = int(method.index_nbytes()) - graph
            ratio = int(method.index_nbytes()) / max(graph, 1)
            ratio_gv = (both + extra) / max(both, 1)
        else:
            nbytes = both
            ratio = both / max(graph, 1)
            ratio_gv = 1.0
        by_method[name] = {
            "bytes": nbytes,
            "ratio": ratio,
            "ratio_graph_vectors": ratio_gv,
        }
    budget = methods["BudgetQuantHNSW"]
    atlas_m = methods["AtlasBudgetQuantHNSW"]
    sidecar_bytes = int(budget.sidecar.nbytes()) if budget.sidecar is not None else 0
    atlas_bytes = int(atlas_m.atlas.nbytes()) if atlas_m.atlas is not None else 0
    return {
        "plain_hnsw_bytes": graph,
        "fp32_vector_bytes": vectors,
        "graph_plus_vectors_bytes": both,
        "sidecar_bytes": sidecar_bytes,
        "atlas_bytes": atlas_bytes,
        "budget_bytes": by_method["BudgetQuantHNSW"]["bytes"],
        "atlas_budget_bytes": by_method["AtlasBudgetQuantHNSW"]["bytes"],
        "budget_ratio": by_method["BudgetQuantHNSW"]["ratio"],
        "atlas_budget_ratio": by_method["AtlasBudgetQuantHNSW"]["ratio"],
        "by_method": by_method,
    }


def _avg_metric(block: dict[str, Any], method: str, key: str) -> float:
    vals = []
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                vals.append(block["cells"][ptype][regime][str(sel)][method][key])
    return _mean(vals)


def _pareto_rows(block: dict[str, Any]) -> list[dict[str, Any]]:
    ram = block["ram"]
    rows = []
    for method in block["methods"]:
        info = ram["by_method"][method]
        rows.append(
            {
                "method": method,
                "recall": _avg_metric(block, method, "recall"),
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
    vs_bitset = 0
    beat_bitset = 0
    cells = 0
    recall_miss = 0
    adv_mid_slow = 0
    adv_mid_cells = 0
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                cell_block = block["cells"][ptype][regime][str(sel)]
                cells += 1
                ours = cell_block[method]
                if ours["recall"] < 0.98:
                    recall_miss += 1
                if ours["p50_ms"] > cell_block["ExactSIMD"]["p50_ms"] + 1e-9:
                    vs_exact += 1
                else:
                    beat_exact += 1
                if ours["p50_ms"] > cell_block["BitsetHNSW"]["p50_ms"] + 1e-9:
                    vs_bitset += 1
                else:
                    beat_bitset += 1
                if regime == "adversarial" and sel in (0.10, 0.25):
                    adv_mid_cells += 1
                    if ours["p50_ms"] > cell_block["ExactSIMD"]["p50_ms"] + 1e-9:
                        adv_mid_slow += 1
    return {
        "cells": cells,
        "recall_below_098": recall_miss,
        "slower_than_exact_p50": vs_exact,
        "faster_or_eq_exact_p50": beat_exact,
        "slower_than_bitset_p50": vs_bitset,
        "faster_or_eq_bitset_p50": beat_bitset,
        "adversarial_10_25_cells": adv_mid_cells,
        "adversarial_10_25_slower_than_exact_p50": adv_mid_slow,
    }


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
    source_meta: dict[str, Any] | None = None,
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

    t_atlas0 = time.perf_counter()
    cpu_atlas0 = time.process_time()
    atlas = AnchorAtlas(dataset.vectors, seed=seed)
    atlas_cpu_s = time.process_time() - cpu_atlas0
    atlas_s = time.perf_counter() - t_atlas0

    t_side0 = time.perf_counter()
    cpu_side0 = time.process_time()
    budget = make_budget_quant_method(
        index,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
    )
    atlas_budget = make_atlas_budget_quant_method(
        index,
        atlas=atlas,
        ef_search=ef_search,
        exact_scan_threshold=exact_scan_threshold,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
        atlas_seed=seed,
    )
    sidecar_cpu_s = time.process_time() - cpu_side0
    sidecar_s = time.perf_counter() - t_side0

    exact = ExactSIMD(dataset.vectors)
    bitset = BitsetHNSW(index, ef_search=ef_search)
    racorn = RACORN1(index, ef_search=ef_search, twohop_cap=m)
    methods = {
        "ExactSIMD": exact,
        "BitsetHNSW": bitset,
        "RACORN1": racorn,
        "BudgetQuantHNSW": budget,
        "AtlasBudgetQuantHNSW": atlas_budget,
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
                for method in (budget, atlas_budget):
                    method.install_predicate_index(wl.index)
                cells[ptype][regime][str(sel)] = {}
                for name in V6_METHODS:
                    cells[ptype][regime][str(sel)][name] = _eval_method(
                        name, methods[name], exact, wl, k, workspace
                    )
                print(f"[{dataset_name}] {ptype}/{regime}/s={sel:.4f} done", flush=True)

    ram = _ram_block(index, methods, last_workload)
    storage = storage_block_for_methods(
        index,
        list(V6_METHODS),
        predicate_index=last_workload.index if last_workload is not None else None,
        sidecar=budget.sidecar,
        atlas=atlas,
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
            "atlas_build_seconds": atlas_s,
            "atlas_build_cpu_s": atlas_cpu_s,
            "sidecar_build_seconds": sidecar_s,
            "sidecar_build_cpu_s": sidecar_cpu_s,
            "exact_scan_threshold": exact_scan_threshold,
            "unfiltered_recall": unfiltered,
            "timing_boundary": TIMING_BOUNDARY,
            "sidecar_kind": sidecar_kind,
            "rerank_k": rerank_k,
            "atlas_k": int(atlas.k),
            "r_hw": float(budget.r_hw),
            "alpha_lat": float(budget.alpha_lat),
            "work_budget_alpha": float(budget.work_budget_alpha),
            "source": source_meta or {},
        },
        "methods": list(V6_METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": cells,
        "ram": ram,
        "storage": storage,
    }
    block["pareto"] = _pareto_rows(block)
    block["win_loss"] = {method: _win_loss(block, method) for method in BUDGET_METHODS}
    return block


def _occam_verdict(hard: dict[str, Any], real: dict[str, Any] | None) -> list[str]:
    lines = []
    for label, block in (("hard_intrinsic", hard), ("real_public", real)):
        if block is None:
            continue
        b = next(r for r in block["pareto"] if r["method"] == "BudgetQuantHNSW")
        a = next(r for r in block["pareto"] if r["method"] == "AtlasBudgetQuantHNSW")
        e = next(r for r in block["pareto"] if r["method"] == "ExactSIMD")
        bit = next(r for r in block["pareto"] if r["method"] == "BitsetHNSW")
        rac = next(r for r in block["pareto"] if r["method"] == "RACORN1")
        wl = block["win_loss"]["BudgetQuantHNSW"]
        lines.append(
            f"{label}: BudgetQuantHNSW grid-mean Recall@10={b['recall']:.3f}, "
            f"p50={b['p50_ms']:.3f} ms, p99={b['p99_ms']:.3f} ms, "
            f"CPU p50={b['cpu_p50_ms']:.3f} ms versus ExactSIMD p50={e['p50_ms']:.3f} ms, "
            f"BitsetHNSW p50={bit['p50_ms']:.3f} ms, RACORN1 p50={rac['p50_ms']:.3f} ms."
        )
        lines.append(
            f"{label}: AtlasBudgetQuantHNSW grid-mean Recall@10={a['recall']:.3f}, "
            f"p50={a['p50_ms']:.3f} ms. Atlas extra RAM {block['ram']['atlas_bytes']} bytes. "
            f"BudgetQuantHNSW beat ExactSIMD p50 in {wl['faster_or_eq_exact_p50']}/{wl['cells']} cells "
            f"and BitsetHNSW p50 in {wl['faster_or_eq_bitset_p50']}/{wl['cells']} cells; "
            f"{wl['recall_below_098']}/{wl['cells']} cells below 0.98 recall."
        )
        rec_delta = abs(b["recall"] - a["recall"])
        p50_delta = abs(b["p50_ms"] - a["p50_ms"])
        if rec_delta <= 0.005 and p50_delta <= 0.15:
            lines.append(
                f"{label}: Occam verdict — dropping Wald-SPRT and the Anchor Atlas matches "
                f"AtlasBudgetQuantHNSW recall/latency within noise "
                f"(Δrecall={rec_delta:.4f}, Δp50={p50_delta:.3f} ms) while saving "
                f"{block['ram']['atlas_bytes']} atlas bytes."
            )
        elif b["p50_ms"] <= a["p50_ms"] + 0.05 and b["recall"] + 1e-9 >= a["recall"] - 0.005:
            lines.append(
                f"{label}: Occam verdict — BudgetQuantHNSW matches or beats AtlasBudgetQuantHNSW "
                f"on recall/latency without the {block['ram']['atlas_bytes']}-byte atlas."
            )
        else:
            lines.append(
                f"{label}: mixed Occam result — BudgetQuantHNSW Recall@10={b['recall']:.3f} "
                f"p50={b['p50_ms']:.3f} ms versus AtlasBudgetQuantHNSW "
                f"Recall@10={a['recall']:.3f} p50={a['p50_ms']:.3f} ms."
            )
    return lines


def run_v6_benchmark(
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
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
    run_real: bool = True,
    real_cache_dir: str | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    hard_ds = generate_hard_intrinsic_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    hard = run_predicate_suite(
        hard_ds,
        dataset_name="hard_intrinsic",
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
        sidecar_kind=sidecar_kind,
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
                sidecar_kind=sidecar_kind,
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

    wall = time.perf_counter() - t0
    verdict = _occam_verdict(hard, real_block)
    datasets = {"hard_intrinsic": hard}
    if real_block is not None:
        datasets[str(real_block["meta"]["dataset"])] = real_block
    build_total = float(hard["meta"]["build_seconds"])
    if real_block is not None:
        build_total += float(real_block["meta"]["build_seconds"])
    return {
        "meta": {
            "version": "v6",
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": n_queries,
            "k": k,
            "m": m,
            "ef_construction": ef_construction,
            "ef_search": ef_search,
            "seed": seed,
            "wall_seconds": wall,
            "build_seconds": build_total,
            "timing_boundary": TIMING_BOUNDARY,
            "sidecar_kind": sidecar_kind,
            "rerank_k": rerank_k,
            "methods": list(V6_METHODS),
            "real_embedding": real_meta,
        },
        "datasets": datasets,
        "hard_intrinsic": hard,
        "real_public": real_block,
        "verdict": verdict,
        "methods": list(V6_METHODS),
        "regimes": list(regimes),
        "selectivities": list(selectivities),
        "predicate_types": list(predicate_types),
        "cells": hard["cells"],
        "ram": hard["ram"],
        "pareto": hard["pareto"],
    }


__all__ = [
    "BUDGET_METHODS",
    "V6_METHODS",
    "default_exact_scan_threshold",
    "run_predicate_suite",
    "run_v6_benchmark",
]
