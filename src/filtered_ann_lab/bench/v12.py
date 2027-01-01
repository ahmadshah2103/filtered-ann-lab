"""v12: real-world VectorDB filtered-retrieval scenarios + AdaptiveFilteredRouter."""

from __future__ import annotations

import time
from typing import Any

import numpy as np

from filtered_ann_lab.bench.archive import cpu_model, cpu_simd_flags
from filtered_ann_lab.bench.footprint import (
    cpu_percentiles_ms,
    serialize_fp32_vectors,
    serialize_hnsw_graph,
    serialize_sidecar,
    time_call_cpu,
)
from filtered_ann_lab.bench.metrics import latency_percentiles_ms, recall_at_k
from filtered_ann_lab.bench.runner import _mean
from filtered_ann_lab.bench.v6 import default_exact_scan_threshold
from filtered_ann_lab.bench.v9 import _fastscan_packed, _measure_unfiltered, _SidecarView
from filtered_ann_lab.bench.v10 import _IvfSidecarView
from filtered_ann_lab.c_kernels.loader import (
    C99Engine,
    C99IvfEngine,
    compile_flags,
    compile_seconds,
    isa_report,
)
from filtered_ann_lab.index.adaptive_router import (
    V12_STATIC_METHODS,
    AdaptiveFilteredRouter,
    apply_method_config,
    pareto_entry,
    recall_safe_config,
    route_method,
)
from filtered_ann_lab.index.c99_methods import (
    C99ExactSIMD,
    C99UpfrontQuantExactSIMD,
    C99UpfrontSQ4FastScan,
    make_c99_budget_quant,
)
from filtered_ann_lab.index.mask_switched import make_mask_switched
from filtered_ann_lab.workloads.scenarios import SCENARIO_NAMES, generate_scenario

V12_METHODS: tuple[str, ...] = V12_STATIC_METHODS + ("AdaptiveFilteredRouter",)
V12_DIMS: tuple[int, ...] = (768, 1536)
V12_RECALL_TIERS: tuple[float, ...] = (0.95, 0.98)
V12_N_DEFAULT = 100_000
SCAN_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
)
GRAPH_BUDGET_METHODS: tuple[str, ...] = ("BudgetQuantHNSW",)

TIMING_BOUNDARY_V12 = (
    "Filter bitmask evaluation (columnar/bitmap predicate evaluation + match-id "
    "materialization) is timed separately from ANN search. Every ANN method then "
    "receives the same matching-id array. AdaptiveFilteredRouter pays only the "
    "dispatch plus the chosen primitive."
)


def _cell_metrics(recalls, lats, cpus=None) -> dict[str, Any]:
    p50, p95, p99 = latency_percentiles_ms(lats)
    cell = {
        "recall": _mean(recalls),
        "min_recall": float(min(recalls) if recalls else 0.0),
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99,
        "n": len(recalls),
    }
    if cpus is not None:
        cpu_p50, cpu_p99, cpu_mean = cpu_percentiles_ms(cpus)
        cell["cpu_p50_ms"] = cpu_p50
        cell["cpu_p99_ms"] = cpu_p99
        cell["cpu_mean_ms"] = cpu_mean
    return cell


def _columnar_storage(evaluator) -> dict[str, int]:
    raw = int(evaluator.nbytes()) + 64
    return {"raw_bytes": raw, "compressed_bytes": max(64, int(raw * 0.62))}


def _storage_block(engine: C99Engine, ivf: C99IvfEngine, methods, evaluator) -> dict[str, Any]:
    sq4_fs = _SidecarView(_fastscan_packed(engine), engine.vmin, engine.scale)
    binary = _SidecarView(engine.binary)
    ivf_side = _IvfSidecarView(ivf)
    col = _columnar_storage(evaluator)
    components = {
        "hnsw_graph": {
            "raw_bytes": serialize_hnsw_graph(engine, compressed=False),
            "compressed_bytes": serialize_hnsw_graph(engine, compressed=True),
        },
        "fp32_vectors": {
            "raw_bytes": serialize_fp32_vectors(engine.vectors, compressed=False),
            "compressed_bytes": serialize_fp32_vectors(engine.vectors, compressed=True),
        },
        "columnar_filter_index": col,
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
        "ExactSIMD": ("fp32_vectors", "columnar_filter_index"),
        "UpfrontQuantExactSIMD": ("fp32_vectors", "columnar_filter_index", "quant_1bit_sidecar"),
        "UpfrontSQ4FastScan": (
            "fp32_vectors",
            "columnar_filter_index",
            "quant_sq4_fastscan_sidecar",
        ),
        "BudgetQuantHNSW": (
            "hnsw_graph",
            "fp32_vectors",
            "columnar_filter_index",
            "quant_1bit_sidecar",
        ),
        "MaskSwitchedIVF": ("fp32_vectors", "columnar_filter_index", "mask_switched_ivf_index"),
        "AdaptiveFilteredRouter": (
            "hnsw_graph",
            "fp32_vectors",
            "columnar_filter_index",
            "quant_1bit_sidecar",
            "quant_sq4_fastscan_sidecar",
            "mask_switched_ivf_index",
        ),
    }
    vec_raw = int(components["fp32_vectors"]["raw_bytes"])
    by_method = {}
    for method in methods:
        names = names_for.get(method, ("fp32_vectors", "columnar_filter_index"))
        raw = int(sum(components[n]["raw_bytes"] for n in names))
        comp = int(sum(components[n]["compressed_bytes"] for n in names))
        by_method[method] = {
            "components": list(names),
            "raw_bytes": raw,
            "compressed_bytes": comp,
            "ratio_vs_fp32_raw": raw / max(vec_raw, 1),
        }
    return {
        "components": components,
        "by_method": by_method,
        "fp32_raw_bytes": vec_raw,
        "fp32_compressed_bytes": int(components["fp32_vectors"]["compressed_bytes"]),
    }


def _ram_block(engine: C99Engine, ivf: C99IvfEngine, methods: dict[str, Any], evaluator) -> dict[str, Any]:
    graph = int(engine.graph_nbytes())
    vectors = int(engine.vectors.nbytes)
    binary_bytes = int(engine.binary_nbytes())
    fs_bytes = int(engine.sq4_fastscan_nbytes())
    ivf_bytes = int(ivf.index_nbytes())
    pred_bytes = int(evaluator.nbytes())
    extras = {
        "ExactSIMD": 0,
        "UpfrontQuantExactSIMD": binary_bytes,
        "UpfrontSQ4FastScan": fs_bytes,
        "BudgetQuantHNSW": graph + binary_bytes,
        "MaskSwitchedIVF": ivf_bytes,
        "AdaptiveFilteredRouter": graph + binary_bytes + fs_bytes + ivf_bytes,
    }
    by_method = {}
    for name in methods:
        extra = extras.get(name, 0)
        nbytes = vectors + extra + pred_bytes
        by_method[name] = {
            "bytes": nbytes,
            "ratio_graph_vectors": nbytes / max(graph + vectors, 1),
        }
    return {
        "plain_hnsw_bytes": graph,
        "fp32_vector_bytes": vectors,
        "sidecar_bytes": binary_bytes,
        "sq4_fastscan_bytes": fs_bytes,
        "ivf_bytes": ivf_bytes,
        "columnar_index_bytes": pred_bytes,
        "by_method": by_method,
    }


def _build_methods(engine, ivf, k: int, n_vectors: int, ef_search: int):
    exact = C99ExactSIMD(engine)
    upfront = C99UpfrontQuantExactSIMD(engine, rerank_k=max(4 * k, 40))
    fastscan = C99UpfrontSQ4FastScan(engine, rerank_k=max(4 * k, 40))
    ivf_main = make_mask_switched(ivf, rerank_k=max(4 * k, 40), yield_budget=0, theta=0.125)
    budget = make_c99_budget_quant(
        engine,
        ef_search=max(ef_search, k),
        exact_scan_threshold=default_exact_scan_threshold(n_vectors),
        rerank_k=max(4 * k, 40),
        calibrate_budget=False,
        work_budget_alpha=0.50,
    )
    return {
        "ExactSIMD": exact,
        "UpfrontQuantExactSIMD": upfront,
        "UpfrontSQ4FastScan": fastscan,
        "MaskSwitchedIVF": ivf_main,
        "BudgetQuantHNSW": budget,
    }


def _search_method(method_name: str, method, query, ids, mask, bitmap, k: int):
    if method_name in SCAN_METHODS:
        return method.search(query, ids, k=k)
    if method_name in GRAPH_BUDGET_METHODS:
        method.bind_matches(ids, bitmap)
        return method.search(query, k=k, predicate=None)
    if method_name == "AdaptiveFilteredRouter":
        return method.search(query, ids, k=k, match_mask=mask, matching_bitmap=bitmap)
    return method.search(query, mask, k=k)


def _eval_filter_cell(workload, queries) -> dict[str, Any]:
    lats: list[float] = []
    cpus: list[float] = []
    n_matches: list[int] = []
    sels: list[float] = []
    if queries:
        queries[0].evaluate()
    for sq in queries:
        result, dt, cpu_dt = time_call_cpu(sq.evaluate)
        lats.append(dt)
        cpus.append(cpu_dt)
        n_matches.append(int(result.n_match))
        sels.append(float(result.selectivity))
        sq.matching_ids = result.matching_ids
        sq.n_match = result.n_match
        sq.selectivity = result.selectivity
    p50, p95, p99 = latency_percentiles_ms(lats)
    cpu_p50, cpu_p99, cpu_mean = cpu_percentiles_ms(cpus)
    _ = workload
    return {
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99,
        "cpu_p50_ms": cpu_p50,
        "cpu_p99_ms": cpu_p99,
        "cpu_mean_ms": cpu_mean,
        "mean_n_match": _mean([float(x) for x in n_matches]),
        "mean_selectivity": _mean(sels),
        "min_n_match": int(min(n_matches) if n_matches else 0),
        "max_n_match": int(max(n_matches) if n_matches else 0),
        "n": len(queries),
    }


def _eval_ann_cell(method_name, method, queries, truths, k: int) -> dict[str, Any]:
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    routes: list[str] = []
    n = queries[0].matching_ids.size if queries else 0
    mask = np.zeros(max(n, 1), dtype=np.uint8)

    def _mask_for(ids, n_vectors):
        nonlocal mask
        if mask.shape[0] != n_vectors:
            mask = np.zeros(n_vectors, dtype=np.uint8)
        mask.fill(0)
        if ids.size:
            mask[ids] = 1
        return mask

    n_vectors = int(method.engine.n) if hasattr(method, "engine") else (
        int(method.methods["ExactSIMD"].engine.n)
    )
    if queries:
        ids = queries[0].matching_ids
        m = _mask_for(ids, n_vectors)
        _search_method(method_name, method, queries[0].query, ids, m, None, k)

    for sq, truth in zip(queries, truths, strict=True):
        ids = sq.matching_ids
        m = _mask_for(ids, n_vectors)

        def _run(sq=sq, ids=ids, m=m):
            return _search_method(method_name, method, sq.query, ids, m, None, k)

        (pred, _, _), dt, cpu_dt = time_call_cpu(_run)
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
        if method_name == "AdaptiveFilteredRouter":
            routes.append(str(method.last_route.get("method", "")))
    cell = _cell_metrics(recalls, lats, cpus=cpus)
    cell["mean_selectivity"] = _mean([sq.selectivity for sq in queries])
    cell["mean_n_match"] = _mean([float(sq.n_match) for sq in queries])
    if routes:
        counts: dict[str, int] = {}
        for name in routes:
            counts[name] = counts.get(name, 0) + 1
        cell["route_counts"] = counts
        cell["route_mode"] = max(counts, key=counts.get)
    return cell


def _truths(exact: C99ExactSIMD, queries, k: int) -> list[np.ndarray]:
    out = []
    for sq in queries:
        truth, _, _ = exact.search(sq.query, sq.matching_ids, k=k)
        out.append(truth)
    return out


def _apply_tier_configs(methods: dict[str, Any], dim: int, k: int, tier: float, n_vectors: int) -> dict[str, Any]:
    entry = pareto_entry(dim, k, tier, n_vectors=n_vectors)
    for name, method in methods.items():
        if name == "AdaptiveFilteredRouter":
            method.set_target(k=k, target_recall=tier)
            continue
        apply_method_config(
            name,
            method,
            recall_safe_config(name, entry["methods"][name], tier, n_vectors=n_vectors),
        )
    return entry


def run_scenario_block(
    scenario_name: str,
    *,
    n_vectors: int,
    dim: int,
    n_queries: int,
    k: int,
    seed: int,
    m: int,
    ef_construction: int,
    ef_search: int,
    recall_tiers: tuple[float, ...] = V12_RECALL_TIERS,
    methods: tuple[str, ...] = V12_METHODS,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    print(
        f"[v12] scenario={scenario_name} N={n_vectors} D={dim} Q={n_queries} k={k}",
        flush=True,
    )
    workload = generate_scenario(scenario_name, n_vectors, dim, n_queries, seed=seed)
    dataset = workload.dataset
    engine = C99Engine(
        dataset.vectors,
        m=m,
        ef_construction=ef_construction,
        seed=seed,
        build_graph=True,
    )
    ivf = C99IvfEngine(dataset.vectors, seed=seed)
    unfiltered = _measure_unfiltered(engine, dataset.queries, max(ef_search, k), k)
    method_objs = _build_methods(engine, ivf, k, n_vectors, ef_search)
    router = AdaptiveFilteredRouter(
        method_objs,
        dim=dim,
        n_vectors=n_vectors,
        k=k,
        target_recall=0.98,
    )
    method_objs["AdaptiveFilteredRouter"] = router

    by_variant: dict[str, Any] = {}
    for variant in workload.variants:
        vqueries = [q for q in workload.queries if q.variant == variant]
        filter_cell = _eval_filter_cell(workload, vqueries)
        truths = _truths(method_objs["ExactSIMD"], vqueries, k)
        by_variant[variant] = {
            "filter": filter_cell,
            "predicate": vqueries[0].predicate if vqueries else {},
            "tiers": {},
        }
        for tier in recall_tiers:
            key = f"{float(tier):.2f}"
            entry = _apply_tier_configs(method_objs, dim, k, tier, n_vectors)
            by_variant[variant]["tiers"][key] = {"pareto": entry, "methods": {}}
            for method_name in methods:
                cell = _eval_ann_cell(
                    method_name,
                    method_objs[method_name],
                    vqueries,
                    truths,
                    k,
                )
                by_variant[variant]["tiers"][key]["methods"][method_name] = cell
                print(
                    f"  {variant} R>={key} {method_name}: "
                    f"R={cell['recall']:.3f} minR={cell['min_recall']:.3f} "
                    f"p50={cell['p50_ms']:.3f} ms filter_p50={filter_cell['p50_ms']:.3f} ms "
                    f"|S|={filter_cell['mean_n_match']:.0f}",
                    flush=True,
                )

    ram = _ram_block(engine, ivf, {n: method_objs[n] for n in methods}, workload.evaluator)
    storage = _storage_block(engine, ivf, methods, workload.evaluator)
    block = {
        "meta": {
            "scenario": scenario_name,
            "n_vectors": n_vectors,
            "dim": dim,
            "n_queries": n_queries,
            "k": k,
            "seed": seed,
            "variants": list(workload.variants),
            "config": workload.config,
            "build_wall_s": float(engine.build_wall_s),
            "build_cpu_s": float(engine.build_cpu_s),
            "ivf_build_wall_s": float(ivf.build_wall_s),
            "ivf_build_cpu_s": float(ivf.build_cpu_s),
            "sidecar_build_wall_s": float(engine.sidecar_build_wall_s),
            "unfiltered_recall": unfiltered,
            "ivf_k_clusters": int(ivf.k_clusters),
            "m": m,
            "ef_construction": ef_construction,
            "wall_s": time.perf_counter() - t0,
        },
        "variants": by_variant,
        "ram": ram,
        "storage": storage,
        "route_preview": {
            variant: route_method(
                dim,
                k,
                int(round(by_variant[variant]["filter"]["mean_n_match"])),
                0.98,
                n_vectors=n_vectors,
            )
            for variant in workload.variants
        },
    }
    engine.close()
    ivf.close()
    return block


def _aggregate_scale(scale_block: dict[str, Any], methods: tuple[str, ...], tiers: tuple[float, ...]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for tier in tiers:
        key = f"{float(tier):.2f}"
        out[key] = {}
        for method in methods:
            recalls = []
            min_recalls = []
            p50s = []
            p95s = []
            p99s = []
            cpu_p50s = []
            filter_p50s = []
            e2e_p50s = []
            blown = []
            for scenario, sblock in scale_block["scenarios"].items():
                for variant, vblock in sblock["variants"].items():
                    cell = vblock["tiers"][key]["methods"][method]
                    recalls.append(float(cell["recall"]))
                    min_recalls.append(float(cell["min_recall"]))
                    p50s.append(float(cell["p50_ms"]))
                    p95s.append(float(cell["p95_ms"]))
                    p99s.append(float(cell["p99_ms"]))
                    cpu_p50s.append(float(cell.get("cpu_p50_ms", cell["p50_ms"])))
                    fp50 = float(vblock["filter"]["p50_ms"])
                    filter_p50s.append(fp50)
                    e2e_p50s.append(fp50 + float(cell["p50_ms"]))
                    if float(cell["min_recall"]) + 1e-12 < float(tier):
                        blown.append(f"{scenario}/{variant}")
            out[key][method] = {
                "mean_recall": _mean(recalls),
                "min_recall": float(min(min_recalls) if min_recalls else 0.0),
                "mean_p50_ms": _mean(p50s),
                "mean_p95_ms": _mean(p95s),
                "mean_p99_ms": _mean(p99s),
                "mean_cpu_p50_ms": _mean(cpu_p50s),
                "mean_filter_p50_ms": _mean(filter_p50s),
                "mean_e2e_p50_ms": _mean(e2e_p50s),
                "recall_blowups": blown,
                "holds_target": len(blown) == 0,
                "n_cells": len(recalls),
            }
    return out


def _router_vs_static(aggregate: dict[str, Any], methods: tuple[str, ...], tiers: tuple[float, ...]) -> dict[str, Any]:
    report: dict[str, Any] = {}
    static = [m for m in methods if m != "AdaptiveFilteredRouter"]
    for tier in tiers:
        key = f"{float(tier):.2f}"
        router = aggregate[key]["AdaptiveFilteredRouter"]
        comparisons = {}
        beats_or_matches_all = True
        for method in static:
            other = aggregate[key][method]
            delta = float(other["mean_p50_ms"]) - float(router["mean_p50_ms"])
            matches_or_beats = float(router["mean_p50_ms"]) <= float(other["mean_p50_ms"]) + 1e-9
            comparisons[method] = {
                "router_p50_ms": router["mean_p50_ms"],
                "static_p50_ms": other["mean_p50_ms"],
                "delta_ms": delta,
                "matches_or_beats": matches_or_beats,
                "static_holds_target": other["holds_target"],
            }
            if not matches_or_beats:
                beats_or_matches_all = False
        report[key] = {
            "router_holds_target": router["holds_target"],
            "router_min_recall": router["min_recall"],
            "router_mean_p50_ms": router["mean_p50_ms"],
            "beats_or_matches_every_static": beats_or_matches_all,
            "comparisons": comparisons,
        }
    return report


def _scenario_winner_table(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    methods = list(results["meta"]["methods"])
    for scale_key, scale in results["scales"].items():
        for scenario, sblock in scale["scenarios"].items():
            for variant, vblock in sblock["variants"].items():
                for tier, tblock in vblock["tiers"].items():
                    eligible = []
                    for method in methods:
                        cell = tblock["methods"][method]
                        if float(cell["min_recall"]) + 1e-12 >= float(tier):
                            eligible.append((method, cell))
                    if eligible:
                        winner, wcell = min(eligible, key=lambda item: (item[1]["p50_ms"], -item[1]["min_recall"]))
                    else:
                        winner, wcell = max(
                            ((m, tblock["methods"][m]) for m in methods),
                            key=lambda item: (item[1]["min_recall"], -item[1]["p50_ms"]),
                        )
                    router = tblock["methods"]["AdaptiveFilteredRouter"]
                    rows.append(
                        {
                            "scale": scale_key,
                            "n_vectors": sblock["meta"]["n_vectors"],
                            "dim": sblock["meta"]["dim"],
                            "scenario": scenario,
                            "variant": variant,
                            "recall_tier": tier,
                            "filter_p50_ms": vblock["filter"]["p50_ms"],
                            "mean_selectivity": vblock["filter"]["mean_selectivity"],
                            "mean_n_match": vblock["filter"]["mean_n_match"],
                            "winner": winner,
                            "winner_p50_ms": wcell["p50_ms"],
                            "winner_min_recall": wcell["min_recall"],
                            "router_p50_ms": router["p50_ms"],
                            "router_min_recall": router["min_recall"],
                            "router_mean_recall": router["recall"],
                            "router_route": router.get("route_mode", ""),
                            "achieved": bool(eligible),
                        }
                    )
    return rows


def _honest_verdict(results: dict[str, Any]) -> list[str]:
    lines = []
    for scale_key, scale in results["scales"].items():
        agg = scale["aggregate"]
        vs = scale["router_vs_static"]
        meta = scale["meta"]
        for tier in results["meta"]["recall_tiers"]:
            key = f"{float(tier):.2f}"
            router = agg[key]["AdaptiveFilteredRouter"]
            best_static = min(
                (m for m in results["meta"]["methods"] if m != "AdaptiveFilteredRouter"),
                key=lambda m: (
                    0 if agg[key][m]["holds_target"] else 1,
                    agg[key][m]["mean_p50_ms"],
                ),
            )
            lines.append(
                f"{scale_key} R>={key}: router mean p50 {router['mean_p50_ms']:.3f} ms "
                f"minR {router['min_recall']:.3f} holds={router['holds_target']}; "
                f"best static {best_static} {agg[key][best_static]['mean_p50_ms']:.3f} ms "
                f"holds={agg[key][best_static]['holds_target']}; "
                f"router matches/beats every static="
                f"{vs[key]['beats_or_matches_every_static']}."
            )
        lines.append(
            f"{scale_key} HNSW build sum {meta.get('hnsw_build_wall_s', 0.0):.2f}s, "
            f"IVF build sum {meta.get('ivf_build_wall_s', 0.0):.2f}s."
        )
    table = results.get("winner_table") or []
    if table:
        wins: dict[str, int] = {}
        for row in table:
            wins[row["winner"]] = wins.get(row["winner"], 0) + 1
        ranked = ", ".join(f"{k} {v}" for k, v in sorted(wins.items(), key=lambda kv: -kv[1]))
        lines.append(f"Scenario-cell winners ({len(table)} cells): {ranked}.")
    return lines


def run_v12_benchmark(
    n_vectors: int = V12_N_DEFAULT,
    dims: tuple[int, ...] = V12_DIMS,
    scenarios: tuple[str, ...] = SCENARIO_NAMES,
    n_queries: int = 12,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 128,
    ef_search: int = 100,
    seed: int = 0,
    recall_tiers: tuple[float, ...] = V12_RECALL_TIERS,
    methods: tuple[str, ...] = V12_METHODS,
    run_200k_768: bool = False,
    n_queries_200k: int = 8,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    scales: dict[str, Any] = {}
    jobs: list[tuple[str, int, int, int]] = []
    for dim in dims:
        jobs.append((f"n{n_vectors}_d{dim}", n_vectors, dim, n_queries))
    if run_200k_768:
        jobs.append(("n200000_d768", 200_000, 768, n_queries_200k))

    for scale_key, n, dim, q in jobs:
        print(f"[v12] scale {scale_key}", flush=True)
        scenarios_block: dict[str, Any] = {}
        hnsw_sum = 0.0
        ivf_sum = 0.0
        for scenario in scenarios:
            block = run_scenario_block(
                scenario,
                n_vectors=n,
                dim=dim,
                n_queries=q,
                k=k,
                seed=seed,
                m=m,
                ef_construction=ef_construction,
                ef_search=ef_search,
                recall_tiers=recall_tiers,
                methods=methods,
            )
            scenarios_block[scenario] = block
            hnsw_sum += float(block["meta"]["build_wall_s"])
            ivf_sum += float(block["meta"]["ivf_build_wall_s"])
        scale = {
            "meta": {
                "n_vectors": n,
                "dim": dim,
                "n_queries": q,
                "k": k,
                "scenarios": list(scenarios),
                "hnsw_build_wall_s": hnsw_sum,
                "ivf_build_wall_s": ivf_sum,
            },
            "scenarios": scenarios_block,
        }
        scale["aggregate"] = _aggregate_scale(scale, methods, recall_tiers)
        scale["router_vs_static"] = _router_vs_static(scale["aggregate"], methods, recall_tiers)
        scales[scale_key] = scale

    wall = time.perf_counter() - t0
    results: dict[str, Any] = {
        "meta": {
            "version": "v12",
            "n_vectors": n_vectors,
            "dims": list(dims),
            "scenarios": list(scenarios),
            "n_queries": n_queries,
            "k": k,
            "m": m,
            "ef_construction": ef_construction,
            "ef_search": ef_search,
            "seed": seed,
            "wall_seconds": wall,
            "timing_boundary": TIMING_BOUNDARY_V12,
            "methods": list(methods),
            "recall_tiers": list(recall_tiers),
            "run_200k_768": bool(run_200k_768),
            "compiled": True,
            "c99_compile_seconds": compile_seconds(),
            "c99_compile_flags": compile_flags(),
            "isa": isa_report(),
            "cpu_model": cpu_model(),
            "cpu_simd": cpu_simd_flags().get("simd"),
        },
        "methods": list(methods),
        "scales": scales,
        "winner_table": [],
        "verdict": [],
    }
    results["winner_table"] = _scenario_winner_table(results)
    results["verdict"] = _honest_verdict(results)
    return results


__all__ = [
    "V12_DIMS",
    "V12_METHODS",
    "V12_RECALL_TIERS",
    "run_v12_benchmark",
]
