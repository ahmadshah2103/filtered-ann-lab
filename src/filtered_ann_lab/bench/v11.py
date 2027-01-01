"""v11: Dimension × k × Recall Pareto frontier sweep for compiled C99 methods."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from filtered_ann_lab.bench.archive import cpu_model, cpu_simd_flags
from filtered_ann_lab.bench.footprint import cpu_percentiles_ms, time_call_cpu
from filtered_ann_lab.bench.metrics import latency_percentiles_ms, recall_at_k
from filtered_ann_lab.bench.runner import TIMING_BOUNDARY, PredicateEvalWorkspace, _mean
from filtered_ann_lab.bench.v6 import default_exact_scan_threshold
from filtered_ann_lab.bench.v9 import _measure_unfiltered
from filtered_ann_lab.bench.v10 import _ram_block, _storage_block
from filtered_ann_lab.c_kernels.loader import (
    C99Engine,
    C99IvfEngine,
    compile_flags,
    compile_seconds,
    isa_report,
)
from filtered_ann_lab.index.c99_methods import (
    C99ExactSIMD,
    C99UpfrontQuantExactSIMD,
    C99UpfrontSQ4FastScan,
    make_c99_budget_quant,
)
from filtered_ann_lab.index.mask_switched import make_mask_switched
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset

V11_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
    "BudgetQuantHNSW",
)
SCAN_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
)
GRAPH_BUDGET_METHODS: tuple[str, ...] = ("BudgetQuantHNSW",)
V11_DIMS: tuple[int, ...] = (128, 384, 768, 1536, 2048)
V11_KS: tuple[int, ...] = (1, 10, 50, 100)
V11_RECALL_TIERS: tuple[float, ...] = (0.90, 0.95, 0.98, 0.99)
V11_SELECTIVITIES: tuple[float, ...] = (0.01, 0.05, 0.10, 0.25)
V11_REGIMES: tuple[str, ...] = ("uncorrelated", "adversarial")
V11_N_DEFAULT = 100_000
V11_N_2048 = 100_000
V11_K_SWEEP_DIM = 384


def n_for_dim(dim: int, n_default: int = V11_N_DEFAULT, n_2048: int = V11_N_2048) -> int:
    return int(n_2048 if int(dim) >= 2048 else n_default)


def tier_key(tier: float) -> str:
    return f"{float(tier):.2f}"


def _unique_sorted(values: list[int], *, lo: int, hi: int) -> tuple[int, ...]:
    out = sorted({int(min(max(v, lo), hi)) for v in values if v > 0})
    return tuple(out)


def rerank_grid(k: int) -> tuple[int, ...]:
    k = int(k)
    return _unique_sorted(
        [k, 2 * k, 4 * k, 8 * k, 16 * k, 40, 100, 400, 1000, 4000],
        lo=k,
        hi=8192,
    )


def yield_grid(k: int) -> tuple[int, ...]:
    k = int(k)
    positives = _unique_sorted(
        [max(k, 64), 128, 256, 512, 1024, 2048, 4096, 8192],
        lo=1,
        hi=1_000_000_000,
    )
    # 0 is the FULL-|A| sentinel used by MaskSwitchedIVF yield mode.
    return positives + (0,)


def ivf_rerank_grid(k: int) -> tuple[int, ...]:
    k = int(k)
    return _unique_sorted([k, 4 * k, 16 * k, 400, 1000, 4000], lo=k, hi=8192)


def budget_ef_grid(k: int) -> tuple[int, ...]:
    k = int(k)
    return _unique_sorted([max(k, 32), max(k, 64), max(k, 100), max(k, 200)], lo=k, hi=1024)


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


def _eval_cached(
    method_name: str,
    method,
    workload,
    truths: list[np.ndarray],
    k: int,
    workspace: PredicateEvalWorkspace,
) -> dict[str, Any]:
    queries = workload.queries
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    dists: list[float] = []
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

    for fq, truth in zip(queries, truths, strict=True):
        (pred, _, stats), dt, cpu_dt = time_call_cpu(lambda fq=fq: _run(fq))
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
        dists.append(float(stats.dist_evals))
    cell = _cell_metrics(recalls, lats, dists, cpus=cpus)
    cell["mean_selectivity"] = _mean([fq.selectivity for fq in queries])
    return cell


def _prepare_cells(
    dataset,
    *,
    seed: int,
    selectivities: tuple[float, ...],
    regimes: tuple[str, ...],
    predicate_type: str,
) -> tuple[dict[str, Any], Any]:
    cells: dict[str, Any] = {}
    last_workload = None
    attr_cache: dict[str, tuple] = {}
    for regime in regimes:
        cells[regime] = {}
        if regime not in attr_cache:
            base = generate_predicate_workload(
                dataset, regime, selectivities[0], predicate_type=predicate_type, seed=seed
            )
            attr_cache[regime] = (base.attrs, base.index)
        attrs, pindex = attr_cache[regime]
        for sel in selectivities:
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
            cells[regime][str(sel)] = wl
    return cells, last_workload


def _exact_truths(exact: C99ExactSIMD, workload, k: int) -> list[np.ndarray]:
    truths = []
    for fq in workload.queries:
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=k)
        truths.append(truth)
    return truths


def _grid_summary(cell_map: dict[str, Any], method: str) -> dict[str, float]:
    recalls = []
    p50s = []
    cpu_p50s = []
    p95s = []
    for regime, by_sel in cell_map.items():
        for sel, methods in by_sel.items():
            row = methods[method]
            recalls.append(float(row["recall"]))
            p50s.append(float(row["p50_ms"]))
            cpu_p50s.append(float(row.get("cpu_p50_ms", row["p50_ms"])))
            p95s.append(float(row.get("p95_ms", row["p50_ms"])))
            _ = sel
    return {
        "mean_recall": _mean(recalls),
        "min_recall": float(min(recalls) if recalls else 0.0),
        "mean_p50_ms": _mean(p50s),
        "mean_p95_ms": _mean(p95s),
        "mean_cpu_p50_ms": _mean(cpu_p50s),
    }


def _select_pareto_point(
    config_rows: list[dict[str, Any]],
    target: float,
) -> dict[str, Any]:
    eligible = [row for row in config_rows if float(row["min_recall"]) + 1e-12 >= target]
    achieved = bool(eligible)
    if eligible:
        pool = eligible
        best = min(
            pool,
            key=lambda row: (
                float(row["mean_p50_ms"]),
                -float(row["min_recall"]),
                -float(row["mean_recall"]),
            ),
        )
    else:
        # Misses report the highest min-cell recall actually reached, then latency.
        best = max(
            config_rows,
            key=lambda row: (
                float(row["min_recall"]),
                float(row["mean_recall"]),
                -float(row["mean_p50_ms"]),
            ),
        )
    out = dict(best)
    out["target_recall"] = float(target)
    out["achieved"] = achieved
    return out


def _apply_config(method_name: str, method, config: dict[str, Any]) -> None:
    if method_name in ("UpfrontQuantExactSIMD", "UpfrontSQ4FastScan"):
        method.rerank_k = int(config["rerank_k"])
    elif method_name == "MaskSwitchedIVF":
        method.rerank_k = int(config["rerank_k"])
        method.yield_budget = int(config["yield_budget"])
        method.yield_mode = True
    elif method_name == "BudgetQuantHNSW":
        method.ef_search = int(config["ef_search"])
        method.work_budget_alpha = float(config["work_budget_alpha"])
        method.alpha_lat = float(config["work_budget_alpha"])
        method.calibrate_budget = False
        method.rerank_k = int(config["rerank_k"])


def _configs_for(method: str, k: int) -> list[dict[str, Any]]:
    if method == "ExactSIMD":
        return [{"name": "exact"}]
    if method in ("UpfrontQuantExactSIMD", "UpfrontSQ4FastScan"):
        return [{"name": f"rerank_{rk}", "rerank_k": rk} for rk in rerank_grid(k)]
    if method == "MaskSwitchedIVF":
        rows = []
        for yb in yield_grid(k):
            for rk in ivf_rerank_grid(k):
                label = "full" if yb <= 0 else str(yb)
                rows.append(
                    {
                        "name": f"yield_{label}_rerank_{rk}",
                        "yield_budget": yb,
                        "rerank_k": rk,
                    }
                )
        return rows
    if method == "BudgetQuantHNSW":
        rows = []
        reranks = _unique_sorted([max(4 * k, 40), 400, 4000], lo=k, hi=8192)
        for ef in budget_ef_grid(k):
            for alpha in (0.15, 0.35, 0.50):
                for rk in reranks:
                    rows.append(
                        {
                            "name": f"ef_{ef}_alpha_{alpha:.2f}_rerank_{rk}",
                            "ef_search": ef,
                            "work_budget_alpha": alpha,
                            "rerank_k": rk,
                        }
                    )
        return rows
    raise ValueError(method)


def run_scale_k_sweep(
    dataset,
    engine: C99Engine,
    ivf: C99IvfEngine,
    *,
    k: int,
    seed: int,
    selectivities: tuple[float, ...] = V11_SELECTIVITIES,
    regimes: tuple[str, ...] = V11_REGIMES,
    predicate_type: str = "equality",
    methods: tuple[str, ...] = V11_METHODS,
    recall_tiers: tuple[float, ...] = V11_RECALL_TIERS,
    exact_scan_threshold: int | None = None,
    ef_search: int = 100,
) -> dict[str, Any]:
    n_vectors = int(dataset.n)
    dim = int(dataset.dim)
    if exact_scan_threshold is None:
        exact_scan_threshold = default_exact_scan_threshold(n_vectors)

    exact = C99ExactSIMD(engine)
    upfront = C99UpfrontQuantExactSIMD(engine, rerank_k=max(4 * k, 40))
    fastscan = C99UpfrontSQ4FastScan(engine, rerank_k=max(4 * k, 40))
    ivf_main = make_mask_switched(ivf, rerank_k=max(4 * k, 40), yield_budget=0, theta=0.125)
    budget = make_c99_budget_quant(
        engine,
        ef_search=max(ef_search, k),
        exact_scan_threshold=exact_scan_threshold,
        rerank_k=max(4 * k, 40),
        calibrate_budget=False,
        work_budget_alpha=0.50,
    )
    method_objs = {
        "ExactSIMD": exact,
        "UpfrontQuantExactSIMD": upfront,
        "UpfrontSQ4FastScan": fastscan,
        "MaskSwitchedIVF": ivf_main,
        "BudgetQuantHNSW": budget,
    }
    workloads, last_workload = _prepare_cells(
        dataset,
        seed=seed,
        selectivities=selectivities,
        regimes=regimes,
        predicate_type=predicate_type,
    )
    workspace = PredicateEvalWorkspace(dataset.n)
    truths: dict[str, dict[str, list[np.ndarray]]] = {}
    for regime in regimes:
        truths[regime] = {}
        for sel in selectivities:
            wl = workloads[regime][str(sel)]
            truths[regime][str(sel)] = _exact_truths(exact, wl, k)

    config_results: dict[str, list[dict[str, Any]]] = {name: [] for name in methods}
    selected_cells: dict[str, Any] = {}

    for method_name in methods:
        configs = _configs_for(method_name, k)
        method = method_objs[method_name]
        print(
            f"[v11 N={n_vectors} D={dim} k={k}] {method_name} configs={len(configs)}",
            flush=True,
        )
        for config in configs:
            _apply_config(method_name, method, config)
            cell_map: dict[str, Any] = {}
            for regime in regimes:
                cell_map[regime] = {}
                for sel in selectivities:
                    wl = workloads[regime][str(sel)]
                    if method_name in GRAPH_BUDGET_METHODS:
                        method.install_predicate_index(wl.index)
                    cell_map[regime][str(sel)] = {
                        method_name: _eval_cached(
                            method_name,
                            method,
                            wl,
                            truths[regime][str(sel)],
                            k,
                            workspace,
                        )
                    }
            summary = _grid_summary(cell_map, method_name)
            row = {
                "method": method_name,
                "config": dict(config),
                "cells": cell_map,
                **summary,
            }
            config_results[method_name].append(row)
            print(
                f"  {config['name']}: minR={summary['min_recall']:.3f} "
                f"meanR={summary['mean_recall']:.3f} p50={summary['mean_p50_ms']:.3f} ms",
                flush=True,
            )

    pareto: dict[str, Any] = {}
    for tier in recall_tiers:
        key = tier_key(tier)
        pareto[key] = {}
        selected_cells[key] = {}
        for method_name in methods:
            point = _select_pareto_point(config_results[method_name], tier)
            exact_point = _select_pareto_point(config_results["ExactSIMD"], tier)
            speedup = float(exact_point["mean_p50_ms"]) / max(float(point["mean_p50_ms"]), 1e-12)
            pareto[key][method_name] = {
                "method": method_name,
                "target_recall": float(tier),
                "achieved": bool(point["achieved"]),
                "config": point["config"],
                "mean_recall": point["mean_recall"],
                "min_recall": point["min_recall"],
                "p50_ms": point["mean_p50_ms"],
                "p95_ms": point["mean_p95_ms"],
                "cpu_p50_ms": point["mean_cpu_p50_ms"],
                "speedup_vs_exact": speedup,
            }
            selected_cells[key][method_name] = point["cells"]

    winners = {}
    for tier in recall_tiers:
        key = tier_key(tier)
        achieved = [
            pareto[key][name]
            for name in methods
            if pareto[key][name]["achieved"]
        ]
        if achieved:
            win = min(achieved, key=lambda row: (row["p50_ms"], -row["min_recall"]))
            winners[key] = {
                "method": win["method"],
                "p50_ms": win["p50_ms"],
                "min_recall": win["min_recall"],
                "speedup_vs_exact": win["speedup_vs_exact"],
                "config": win["config"],
            }
        else:
            winners[key] = None

    ram = _ram_block(engine, ivf, {n: method_objs[n] for n in methods}, last_workload)
    storage = _storage_block(
        engine, ivf, methods, last_workload.index if last_workload is not None else None
    )

    compact_configs = {
        name: [
            {
                "config": row["config"],
                "mean_recall": row["mean_recall"],
                "min_recall": row["min_recall"],
                "mean_p50_ms": row["mean_p50_ms"],
                "mean_p95_ms": row["mean_p95_ms"],
                "mean_cpu_p50_ms": row["mean_cpu_p50_ms"],
            }
            for row in rows
        ]
        for name, rows in config_results.items()
    }
    return {
        "meta": {
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": int(dataset.queries.shape[0]),
            "k": int(k),
            "seed": seed,
            "selectivities": list(selectivities),
            "regimes": list(regimes),
            "predicate_type": predicate_type,
            "recall_tiers": list(recall_tiers),
            "methods": list(methods),
        },
        "configs": compact_configs,
        "pareto": pareto,
        "winners": winners,
        "selected_cells": selected_cells,
        "ram": ram,
        "storage": storage,
    }


def _build_block(
    *,
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int,
    m: int,
    ef_construction: int,
    ks: tuple[int, ...],
    selectivities: tuple[float, ...],
    regimes: tuple[str, ...],
    methods: tuple[str, ...],
    recall_tiers: tuple[float, ...],
    ef_search: int,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    dataset = generate_hard_intrinsic_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
    engine = C99Engine(
        dataset.vectors,
        m=m,
        ef_construction=ef_construction,
        seed=seed,
        build_graph=True,
    )
    ivf = C99IvfEngine(dataset.vectors, seed=seed)
    unfiltered = _measure_unfiltered(engine, dataset.queries, max(ef_search, max(ks)), max(ks))
    by_k: dict[str, Any] = {}
    for k in ks:
        by_k[str(k)] = run_scale_k_sweep(
            dataset,
            engine,
            ivf,
            k=k,
            seed=seed,
            selectivities=selectivities,
            regimes=regimes,
            methods=methods,
            recall_tiers=recall_tiers,
            ef_search=ef_search,
        )
        by_k[str(k)]["meta"]["build_wall_s"] = float(engine.build_wall_s)
        by_k[str(k)]["meta"]["build_cpu_s"] = float(engine.build_cpu_s)
        by_k[str(k)]["meta"]["ivf_build_wall_s"] = float(ivf.build_wall_s)
        by_k[str(k)]["meta"]["ivf_build_cpu_s"] = float(ivf.build_cpu_s)
        by_k[str(k)]["meta"]["sidecar_build_wall_s"] = float(engine.sidecar_build_wall_s)
        by_k[str(k)]["meta"]["unfiltered_recall"] = unfiltered
        by_k[str(k)]["meta"]["ivf_k_clusters"] = int(ivf.k_clusters)
        by_k[str(k)]["meta"]["m"] = m
        by_k[str(k)]["meta"]["ef_construction"] = ef_construction
    block = {
        "meta": {
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": n_queries,
            "ks": list(ks),
            "build_wall_s": float(engine.build_wall_s),
            "build_cpu_s": float(engine.build_cpu_s),
            "ivf_build_wall_s": float(ivf.build_wall_s),
            "ivf_build_cpu_s": float(ivf.build_cpu_s),
            "sidecar_build_wall_s": float(engine.sidecar_build_wall_s),
            "unfiltered_recall": unfiltered,
            "ivf_k_clusters": int(ivf.k_clusters),
            "wall_s": time.perf_counter() - t0,
        },
        "by_k": by_k,
        "ram": by_k[str(ks[0])]["ram"],
        "storage": by_k[str(ks[0])]["storage"],
    }
    engine.close()
    ivf.close()
    return block


def _matrix_from_blocks(
    blocks: dict[str, Any],
    *,
    row_key: str,
    k: int | None,
    methods: tuple[str, ...],
    recall_tiers: tuple[float, ...],
) -> dict[str, Any]:
    matrix: dict[str, Any] = {}
    winners: dict[str, Any] = {}
    for row_id, block in blocks.items():
        use_k = int(k if k is not None else block["meta"]["ks"][0])
        sweep = block["by_k"][str(use_k)]
        matrix[str(row_id)] = {
            "n_vectors": block["meta"]["n_vectors"],
            "dim": block["meta"]["dim"],
            "k": use_k,
            "build_wall_s": block["meta"]["build_wall_s"],
            "ivf_build_wall_s": block["meta"]["ivf_build_wall_s"],
            "ram": block["ram"]["by_method"],
            "storage": block["storage"]["by_method"],
            "tiers": {},
        }
        winners[str(row_id)] = {}
        for tier in recall_tiers:
            key = tier_key(tier)
            matrix[str(row_id)]["tiers"][key] = {}
            for method in methods:
                point = sweep["pareto"][key][method]
                matrix[str(row_id)]["tiers"][key][method] = {
                    "p50_ms": point["p50_ms"],
                    "cpu_p50_ms": point["cpu_p50_ms"],
                    "min_recall": point["min_recall"],
                    "mean_recall": point["mean_recall"],
                    "speedup_vs_exact": point["speedup_vs_exact"],
                    "achieved": point["achieved"],
                    "config": point["config"],
                }
            winners[str(row_id)][key] = sweep["winners"][key]
        _ = row_key
    return {"cells": matrix, "winners": winners}


def _honest_verdict(results: dict[str, Any]) -> list[str]:
    lines = []
    dmat = results["matrices"]["d_recall"]
    kmat = results["matrices"]["k_recall"]
    for dim, row in dmat["cells"].items():
        bits = []
        for tier, win in dmat["winners"][dim].items():
            if win is None:
                bits.append(f"R>={tier}: none")
            else:
                bits.append(
                    f"R>={tier}: {win['method']} {win['p50_ms']:.3f} ms "
                    f"({win['speedup_vs_exact']:.2f}x ExactSIMD)"
                )
        lines.append(
            f"D={dim} N={row['n_vectors']} k={row['k']}: " + "; ".join(bits) + "."
        )
    for k, row in kmat["cells"].items():
        bits = []
        for tier, win in kmat["winners"][k].items():
            if win is None:
                bits.append(f"R>={tier}: none")
            else:
                bits.append(
                    f"R>={tier}: {win['method']} {win['p50_ms']:.3f} ms "
                    f"({win['speedup_vs_exact']:.2f}x ExactSIMD)"
                )
        lines.append(
            f"k={k} N={row['n_vectors']} D={row['dim']}: " + "; ".join(bits) + "."
        )
    disk = results.get("disk_check") or {}
    if disk:
        lines.append(
            f"MaskSwitchedIVF disk vs raw FP32: {disk.get('ratio_vs_fp32_raw', 0.0):.3f}× "
            f"at N={disk.get('n_vectors')} D={disk.get('dim')}."
        )
    return lines


def run_v11_benchmark(
    n_vectors: int = V11_N_DEFAULT,
    n_vectors_2048: int = V11_N_2048,
    dims: tuple[int, ...] = V11_DIMS,
    ks: tuple[int, ...] = V11_KS,
    k_default: int = 10,
    k_sweep_dim: int = V11_K_SWEEP_DIM,
    n_queries: int = 16,
    m: int = 16,
    ef_construction: int = 128,
    ef_search: int = 100,
    seed: int = 0,
    selectivities: tuple[float, ...] = V11_SELECTIVITIES,
    regimes: tuple[str, ...] = V11_REGIMES,
    methods: tuple[str, ...] = V11_METHODS,
    recall_tiers: tuple[float, ...] = V11_RECALL_TIERS,
    run_200k_768: bool = False,
    n_queries_200k: int = 12,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    dim_blocks: dict[str, Any] = {}
    for dim in dims:
        n = n_for_dim(dim, n_default=n_vectors, n_2048=n_vectors_2048)
        print(f"[v11] building D={dim} N={n} Q={n_queries} k={k_default}", flush=True)
        dim_blocks[str(dim)] = _build_block(
            n_vectors=n,
            dim=dim,
            n_queries=n_queries,
            seed=seed,
            m=m,
            ef_construction=ef_construction,
            ks=(k_default,),
            selectivities=selectivities,
            regimes=regimes,
            methods=methods,
            recall_tiers=recall_tiers,
            ef_search=ef_search,
        )

    k_blocks: dict[str, Any] = {}
    k_dim_key = str(k_sweep_dim)
    if k_dim_key in dim_blocks and tuple(ks) != (k_default,):
        # Rebuild the k-sweep dimension so every k shares one index build.
        n = n_for_dim(k_sweep_dim, n_default=n_vectors, n_2048=n_vectors_2048)
        print(f"[v11] k-sweep D={k_sweep_dim} N={n} ks={list(ks)}", flush=True)
        k_source = _build_block(
            n_vectors=n,
            dim=k_sweep_dim,
            n_queries=n_queries,
            seed=seed,
            m=m,
            ef_construction=ef_construction,
            ks=ks,
            selectivities=selectivities,
            regimes=regimes,
            methods=methods,
            recall_tiers=recall_tiers,
            ef_search=ef_search,
        )
        for k in ks:
            k_blocks[str(k)] = {
                "meta": {
                    **k_source["meta"],
                    "ks": [k],
                    "k": k,
                },
                "by_k": {str(k): k_source["by_k"][str(k)]},
                "ram": k_source["by_k"][str(k)]["ram"],
                "storage": k_source["by_k"][str(k)]["storage"],
            }
        # Keep D-sweep k=10 numbers from the dedicated D block for that dimension.
        if str(k_default) in k_source["by_k"] and k_dim_key in dim_blocks:
            dim_blocks[k_dim_key]["by_k"][str(k_default)] = k_source["by_k"][str(k_default)]
            dim_blocks[k_dim_key]["ram"] = k_source["ram"]
            dim_blocks[k_dim_key]["storage"] = k_source["storage"]
    else:
        for dim_key, block in dim_blocks.items():
            if int(dim_key) == int(k_sweep_dim):
                for k in ks:
                    if str(k) in block["by_k"]:
                        k_blocks[str(k)] = {
                            "meta": {**block["meta"], "ks": [k], "k": k},
                            "by_k": {str(k): block["by_k"][str(k)]},
                            "ram": block["ram"],
                            "storage": block["storage"],
                        }

    extra_200k = None
    if run_200k_768:
        print("[v11] optional N=200000 D=768 k=10", flush=True)
        extra_200k = _build_block(
            n_vectors=200_000,
            dim=768,
            n_queries=n_queries_200k,
            seed=seed,
            m=m,
            ef_construction=ef_construction,
            ks=(k_default,),
            selectivities=selectivities,
            regimes=regimes,
            methods=methods,
            recall_tiers=recall_tiers,
            ef_search=ef_search,
        )

    d_recall = _matrix_from_blocks(
        dim_blocks, row_key="dim", k=k_default, methods=methods, recall_tiers=recall_tiers
    )
    k_recall = _matrix_from_blocks(
        k_blocks, row_key="k", k=None, methods=methods, recall_tiers=recall_tiers
    )
    disk_src = dim_blocks.get("384") or next(iter(dim_blocks.values()))
    disk_ms = disk_src["storage"]["by_method"]["MaskSwitchedIVF"]
    wall = time.perf_counter() - t0
    results: dict[str, Any] = {
        "meta": {
            "version": "v11",
            "n_vectors": n_vectors,
            "n_vectors_2048": n_vectors_2048,
            "dims": list(dims),
            "ks": list(ks),
            "k_default": k_default,
            "k_sweep_dim": k_sweep_dim,
            "n_queries": n_queries,
            "m": m,
            "ef_construction": ef_construction,
            "ef_search": ef_search,
            "seed": seed,
            "wall_seconds": wall,
            "timing_boundary": TIMING_BOUNDARY,
            "methods": list(methods),
            "recall_tiers": list(recall_tiers),
            "selectivities": list(selectivities),
            "regimes": list(regimes),
            "compiled": True,
            "c99_compile_seconds": compile_seconds(),
            "c99_compile_flags": compile_flags(),
            "isa": isa_report(),
            "cpu_model": cpu_model(),
            "cpu_simd": cpu_simd_flags().get("simd"),
            "dataset": "hard_intrinsic",
            "predicate_type": "equality",
        },
        "methods": list(methods),
        "dim_sweep": dim_blocks,
        "k_sweep": k_blocks,
        "optional_200k_768": extra_200k,
        "matrices": {"d_recall": d_recall, "k_recall": k_recall},
        "disk_check": {
            "n_vectors": disk_src["meta"]["n_vectors"],
            "dim": disk_src["meta"]["dim"],
            "raw_bytes": disk_ms["raw_bytes"],
            "compressed_bytes": disk_ms["compressed_bytes"],
            "ratio_vs_fp32_raw": disk_ms["ratio_vs_fp32_raw"],
            "fp32_raw_bytes": disk_src["storage"]["fp32_raw_bytes"],
        },
        "verdict": [],
    }
    results["verdict"] = _honest_verdict(results)
    return results


__all__ = [
    "V11_DIMS",
    "V11_KS",
    "V11_METHODS",
    "V11_RECALL_TIERS",
    "n_for_dim",
    "run_v11_benchmark",
]
