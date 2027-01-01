"""v5 experiments: trigger-mechanism ablation and N=50K–200K scaling curve."""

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
from filtered_ann_lab.index.atlas_hnsw import make_atlas_policy
from filtered_ann_lab.index.bitset import BitsetHNSW
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.racorn import RACORN1
from filtered_ann_lab.index.triggers import TRIGGER_POLICIES
from filtered_ann_lab.workloads.filters import (
    default_trap_local_k,
    generate_extreme_trap_workload,
    generate_predicate_workload,
    local_match_rate,
    nearest_query_ids,
    workload_index_for_query,
)
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset

ABLATION_CELLS: tuple[tuple[str, str, float], ...] = (
    ("extreme_trap", "trap", 0.15),
    ("extreme_trap", "trap", 0.25),
    ("uncorrelated", "false_alarm", 0.15),
    ("uncorrelated", "false_alarm", 0.25),
    ("adversarial", "standard", 0.10),
    ("adversarial", "standard", 0.15),
    ("adversarial", "standard", 0.25),
)

SCALING_NS: tuple[int, ...] = (50_000, 100_000, 200_000)
SCALING_SELECTIVITIES: tuple[float, ...] = (0.01, 0.05, 0.10, 0.25)
SCALING_REGIMES: tuple[str, ...] = ("adversarial", "uncorrelated")
SCALING_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "BitsetHNSW",
    "RACORN1",
    "AtlasAdaptiveHNSW+QuantCutover",
)

# Keep mid-selectivity cells on the graph path so trigger policies are observable.
# v4's 0.17 N floor would send 10% and 15% of N=50K straight to ExactSIMD.
V5_EXACT_SCAN_THRESHOLD = 512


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


def _make_workload(dataset, regime: str, selectivity: float, seed: int, cache: dict):
    if regime == "extreme_trap":
        return generate_extreme_trap_workload(dataset, selectivity, seed=seed)
    if regime not in cache:
        base = generate_predicate_workload(
            dataset, regime, selectivity, predicate_type="equality", seed=seed
        )
        cache[regime] = (base.attrs, base.index)
    attrs, pindex = cache[regime]
    return generate_predicate_workload(
        dataset,
        regime,
        selectivity,
        predicate_type="equality",
        seed=seed,
        attrs=attrs,
        pindex=pindex,
    )


def _eval_trap_local_rates(dataset, workload) -> dict[str, float]:
    local_k = default_trap_local_k(dataset.n)
    rates = []
    globals_ = []
    for fq in workload.queries:
        near = nearest_query_ids(dataset, fq.query, local_k)
        rates.append(local_match_rate(fq.matching_mask, near))
        globals_.append(fq.selectivity)
    return {
        "local_k": local_k,
        "mean_local_match_rate": _mean(rates),
        "max_local_match_rate": float(max(rates) if rates else 0.0),
        "mean_global_selectivity": _mean(globals_),
    }


def _hnsw_success_mask(upfront, exact, workload, k: int, workspace) -> list[bool]:
    success = []
    for qi, fq in enumerate(workload.queries):
        pindex = workload_index_for_query(workload, qi)
        ids, _, bitmap = workspace.evaluate(pindex, fq.predicate)
        upfront.install_predicate_index(pindex)
        upfront.bind_matches(ids, bitmap)
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=k)
        pred, _, _ = upfront.search(fq.query, k=k, predicate=None, selectivity_hint=fq.selectivity)
        success.append(recall_at_k(pred, truth, k=k) >= 1.0 - 1e-12)
    return success


def _eval_policy_cell(
    method,
    exact,
    workload,
    k: int,
    workspace,
    hnsw_success: list[bool] | None,
) -> dict[str, Any]:
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    dists: list[float] = []
    trigger_hops: list[float] = []
    trigger_evals: list[float] = []
    detector_fires = 0
    midsearch = 0
    fp = 0
    n_success = 0
    if workload.queries:
        pindex0 = workload_index_for_query(workload, 0)
        ids, _, bitmap = workspace.evaluate(pindex0, workload.queries[0].predicate)
        method.install_predicate_index(pindex0)
        method.bind_matches(ids, bitmap)
        method.search(
            workload.queries[0].query,
            k=k,
            predicate=None,
            selectivity_hint=workload.queries[0].selectivity,
        )

    for qi, fq in enumerate(workload.queries):
        pindex = workload_index_for_query(workload, qi)
        ids, _, bitmap = workspace.evaluate(pindex, fq.predicate)
        method.install_predicate_index(pindex)
        method.bind_matches(ids, bitmap)
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=k)

        def _run(fq=fq):
            return method.search(
                fq.query, k=k, predicate=None, selectivity_hint=fq.selectivity
            )

        (pred, _, stats), dt, cpu_dt = time_call_cpu(_run)
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
        dists.append(float(stats.dist_evals))
        fired = bool(method.last_midsearch_cutover)
        detector_fired = bool(method.last_trigger_fired)
        if detector_fired:
            detector_fires += 1
            trigger_hops.append(float(method.last_trigger_hops))
            trigger_evals.append(float(method.last_trigger_dist_evals))
        elif fired and method.trigger_policy == "BudgetOnly":
            trigger_hops.append(float(method.last_trigger_hops))
            trigger_evals.append(float(method.last_trigger_dist_evals))
        if fired:
            midsearch += 1
        if hnsw_success is not None:
            if hnsw_success[qi]:
                n_success += 1
                if fired:
                    fp += 1
    cell = _cell_metrics(recalls, lats, dists, cpus=cpus)
    nq = max(len(workload.queries), 1)
    cell["detector_fire_rate"] = detector_fires / nq
    cell["midsearch_cutover_rate"] = midsearch / nq
    cell["mean_time_to_detect_hops"] = _mean(trigger_hops)
    cell["mean_time_to_detect_evals"] = _mean(trigger_evals)
    cell["n_triggers"] = midsearch
    if hnsw_success is not None:
        cell["hnsw_success_rate"] = n_success / nq
        cell["false_positive_cutover_rate"] = fp / nq
        cell["false_positive_among_success"] = (fp / n_success) if n_success else 0.0
    else:
        cell["hnsw_success_rate"] = 0.0
        cell["false_positive_cutover_rate"] = 0.0
        cell["false_positive_among_success"] = 0.0
    cell["mean_selectivity"] = _mean([fq.selectivity for fq in workload.queries])
    return cell


def run_trigger_ablation(
    n_vectors: int = 50_000,
    dim: int = 384,
    n_queries: int = 50,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 200,
    ef_search: int = 100,
    seed: int = 0,
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
    policies: tuple[str, ...] = TRIGGER_POLICIES,
    cells: tuple[tuple[str, str, float], ...] = ABLATION_CELLS,
) -> dict[str, Any]:
    dataset = generate_hard_intrinsic_dataset(
        n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
    )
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

    methods = {}
    t_side0 = time.perf_counter()
    cpu_side0 = time.process_time()
    for policy in policies:
        methods[policy] = make_atlas_policy(
            index,
            policy,
            atlas=atlas,
            ef_search=ef_search,
            exact_scan_threshold=V5_EXACT_SCAN_THRESHOLD,
            sidecar_kind=sidecar_kind,
            rerank_k=rerank_k,
            atlas_seed=seed,
        )
    sidecar_cpu_s = time.process_time() - cpu_side0
    sidecar_s = time.perf_counter() - t_side0
    wald = methods.get("WaldSPRT") or next(iter(methods.values()))
    upfront = methods.get("UpfrontOnly")
    exact = ExactSIMD(dataset.vectors)
    workspace = PredicateEvalWorkspace(dataset.n)
    cache: dict = {}
    results_cells: dict[str, Any] = {}
    trap_checks: dict[str, Any] = {}
    last_workload = None

    for regime, family, sel in cells:
        key = f"{regime}|{family}|{sel}"
        wl = _make_workload(dataset, regime, sel, seed, cache)
        last_workload = wl
        if regime == "extreme_trap":
            trap_checks[str(sel)] = _eval_trap_local_rates(dataset, wl)
        hnsw_success = None
        if family == "false_alarm" and upfront is not None:
            hnsw_success = _hnsw_success_mask(upfront, exact, wl, k, workspace)
        results_cells[key] = {
            "regime": regime,
            "family": family,
            "selectivity": sel,
            "policies": {},
        }
        for policy in policies:
            results_cells[key]["policies"][policy] = _eval_policy_cell(
                methods[policy], exact, wl, k, workspace, hnsw_success
            )
        print(f"[ablation] {regime}/{family}/s={sel:.2f} done", flush=True)

    sidecar_bytes = int(wald.sidecar.nbytes()) if wald.sidecar is not None else 0
    atlas_bytes = int(atlas.nbytes())
    graph_bytes = int(index.graph_nbytes())
    vector_bytes = int(index.vectors.nbytes)
    return {
        "meta": {
            "dataset": "hard_intrinsic",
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
            "unfiltered_recall": unfiltered,
            "exact_scan_threshold": V5_EXACT_SCAN_THRESHOLD,
            "atlas_k": int(atlas.k),
            "atlas_bytes": atlas_bytes,
            "sidecar_bytes": sidecar_bytes,
            "graph_bytes": graph_bytes,
            "fp32_vector_bytes": vector_bytes,
            "timing_boundary": TIMING_BOUNDARY,
            "predicate_type": "equality",
            "naive_window": 30,
            "naive_threshold": 0.05,
            "policies": list(policies),
        },
        "trap_checks": trap_checks,
        "cells": results_cells,
        "policies": list(policies),
        "storage": storage_block_for_methods(
            index,
            list(policies),
            predicate_index=(
                cache["uncorrelated"][1]
                if "uncorrelated" in cache
                else (last_workload.index if last_workload is not None else None)
            ),
            sidecar=wald.sidecar,
            atlas=atlas,
        ),
    }


def _eval_scaling_method(method_name, method, exact, workload, k, workspace):
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    dists: list[float] = []
    if workload.queries:
        fq = workload.queries[0]
        ids, mask, bitmap = workspace.evaluate(workload.index, fq.predicate)
        if method_name == "ExactSIMD":
            method.search(fq.query, ids, k=k)
        elif method_name == "AtlasAdaptiveHNSW+QuantCutover":
            method.bind_matches(ids, bitmap)
            method.search(fq.query, k=k, predicate=None, selectivity_hint=fq.selectivity)
        else:
            method.search(fq.query, mask, k=k)
    for fq in workload.queries:
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=k)

        def _run(fq=fq):
            ids, mask, bitmap = workspace.evaluate(workload.index, fq.predicate)
            if method_name == "ExactSIMD":
                return method.search(fq.query, ids, k=k)
            if method_name == "AtlasAdaptiveHNSW+QuantCutover":
                method.install_predicate_index(workload.index)
                method.bind_matches(ids, bitmap)
                return method.search(
                    fq.query, k=k, predicate=None, selectivity_hint=fq.selectivity
                )
            return method.search(fq.query, mask, k=k)

        (pred, _, stats), dt, cpu_dt = time_call_cpu(_run)
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
        dists.append(float(stats.dist_evals))
    return _cell_metrics(recalls, lats, dists, cpus=cpus)


def _ram_for_n(index, atlas_method) -> dict[str, Any]:
    graph = int(index.graph_nbytes())
    vectors = int(index.vectors.nbytes)
    both = graph + vectors
    atlas_bytes = int(atlas_method.index_nbytes())
    extra = atlas_bytes - graph
    return {
        "plain_hnsw_bytes": graph,
        "fp32_vector_bytes": vectors,
        "graph_plus_vectors_bytes": both,
        "by_method": {
            "ExactSIMD": {
                "bytes": vectors,
                "ratio_vs_graph": vectors / max(graph, 1),
                "ratio_vs_graph_fp32": vectors / max(both, 1),
            },
            "BitsetHNSW": {
                "bytes": both,
                "ratio_vs_graph": both / max(graph, 1),
                "ratio_vs_graph_fp32": 1.0,
            },
            "RACORN1": {
                "bytes": both,
                "ratio_vs_graph": both / max(graph, 1),
                "ratio_vs_graph_fp32": 1.0,
            },
            "AtlasAdaptiveHNSW+QuantCutover": {
                "bytes": atlas_bytes + vectors,
                "ratio_vs_graph": atlas_bytes / max(graph, 1),
                "ratio_vs_graph_fp32": (both + extra) / max(both, 1),
            },
        },
        "atlas_bytes": int(atlas_method.atlas.nbytes()),
        "sidecar_bytes": int(atlas_method.sidecar.nbytes()) if atlas_method.sidecar else 0,
        "atlas_method_bytes": atlas_bytes,
    }


def run_scaling_curve(
    ns: tuple[int, ...] = SCALING_NS,
    dim: int = 384,
    n_queries: int = 30,
    k: int = 10,
    m: int = 16,
    ef_construction: int = 128,
    ef_search: int = 100,
    seed: int = 0,
    selectivities: tuple[float, ...] = SCALING_SELECTIVITIES,
    regimes: tuple[str, ...] = SCALING_REGIMES,
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
) -> dict[str, Any]:
    by_n: dict[str, Any] = {}
    for n_vectors in ns:
        dataset = generate_hard_intrinsic_dataset(
            n_vectors=n_vectors, dim=dim, n_queries=n_queries, seed=seed
        )
        index = HNSWIndex(dataset.vectors, m=m, ef_construction=ef_construction, seed=seed)
        t0 = time.perf_counter()
        cpu0 = time.process_time()
        index.build()
        build_cpu_s = time.process_time() - cpu0
        build_s = time.perf_counter() - t0
        unfiltered = measure_unfiltered_recall(index, dataset.queries, ef_search, k=k)
        exact = ExactSIMD(dataset.vectors)
        bitset = BitsetHNSW(index, ef_search=ef_search)
        racorn = RACORN1(index, ef_search=ef_search, twohop_cap=m)
        atlas = make_atlas_policy(
            index,
            "WaldSPRT",
            ef_search=ef_search,
            exact_scan_threshold=V5_EXACT_SCAN_THRESHOLD,
            sidecar_kind=sidecar_kind,
            rerank_k=rerank_k,
            atlas_seed=seed,
        )
        methods = {
            "ExactSIMD": exact,
            "BitsetHNSW": bitset,
            "RACORN1": racorn,
            "AtlasAdaptiveHNSW+QuantCutover": atlas,
        }
        workspace = PredicateEvalWorkspace(dataset.n)
        cache: dict = {}
        cells: dict[str, Any] = {}
        last_workload = None
        for regime in regimes:
            cells[regime] = {}
            for sel in selectivities:
                wl = _make_workload(dataset, regime, sel, seed, cache)
                last_workload = wl
                cells[regime][str(sel)] = {}
                for name in SCALING_METHODS:
                    cells[regime][str(sel)][name] = _eval_scaling_method(
                        name, methods[name], exact, wl, k, workspace
                    )
                print(f"[scale N={n_vectors}] {regime}/s={sel:.2f} done", flush=True)
        ram = _ram_for_n(index, atlas)
        speedups = []
        for regime in regimes:
            for sel in selectivities:
                block = cells[regime][str(sel)]
                atlas_p50 = block["AtlasAdaptiveHNSW+QuantCutover"]["p50_ms"]
                exact_p50 = block["ExactSIMD"]["p50_ms"]
                bitset_p50 = block["BitsetHNSW"]["p50_ms"]
                speedups.append(
                    {
                        "regime": regime,
                        "selectivity": sel,
                        "atlas_p50_ms": atlas_p50,
                        "exact_p50_ms": exact_p50,
                        "bitset_p50_ms": bitset_p50,
                        "speedup_vs_exact": (exact_p50 / atlas_p50) if atlas_p50 > 0 else 0.0,
                        "speedup_vs_bitset": (bitset_p50 / atlas_p50) if atlas_p50 > 0 else 0.0,
                    }
                )
        by_n[str(n_vectors)] = {
            "meta": {
                "n_vectors": n_vectors,
                "dim": dim,
                "n_queries": n_queries,
                "m": m,
                "ef_construction": ef_construction,
                "ef_search": ef_search,
                "build_seconds": build_s,
                "build_wall_s": build_s,
                "build_cpu_s": build_cpu_s,
                "unfiltered_recall": unfiltered,
                "exact_scan_threshold": V5_EXACT_SCAN_THRESHOLD,
                "atlas_k": int(atlas.atlas.k),
            },
            "cells": cells,
            "ram": ram,
            "storage": storage_block_for_methods(
                index,
                list(SCALING_METHODS),
                predicate_index=last_workload.index if last_workload is not None else None,
                sidecar=atlas.sidecar,
                atlas=atlas.atlas,
            ),
            "speedups": speedups,
        }
        print(
            f"[scale N={n_vectors}] build={build_s:.2f}s unfiltered_recall={unfiltered:.4f}",
            flush=True,
        )
    return {
        "meta": {
            "dataset": "hard_intrinsic",
            "dim": dim,
            "n_queries": n_queries,
            "k": k,
            "m": m,
            "ef_construction": ef_construction,
            "ef_search": ef_search,
            "seed": seed,
            "ns": list(ns),
            "selectivities": list(selectivities),
            "regimes": list(regimes),
            "methods": list(SCALING_METHODS),
            "predicate_type": "equality",
            "timing_boundary": TIMING_BOUNDARY,
            "note": (
                "Scaling uses M=16, efConstruction=128, efSearch=100 so the "
                "50K–200K curve stays inside a practical CPU wall-time budget."
            ),
        },
        "by_n": by_n,
    }


def _ablation_verdict(ablation: dict[str, Any]) -> list[str]:
    cells = ablation["cells"]
    lines = []

    def _avg(policy: str, family: str, key: str) -> float:
        vals = []
        for cell in cells.values():
            if cell["family"] != family:
                continue
            vals.append(float(cell["policies"][policy][key]))
        return _mean(vals)

    families = ("trap", "false_alarm", "standard")
    summary = {}
    for policy in ablation["policies"]:
        summary[policy] = {
            family: {
                "recall": _avg(policy, family, "recall"),
                "p50_ms": _avg(policy, family, "p50_ms"),
                "p99_ms": _avg(policy, family, "p99_ms"),
                "fp": _avg(policy, family, "false_positive_cutover_rate"),
                "ttd_hops": _avg(policy, family, "mean_time_to_detect_hops"),
                "ttd_evals": _avg(policy, family, "mean_time_to_detect_evals"),
                "fire": _avg(policy, family, "detector_fire_rate"),
                "mid": _avg(policy, family, "midsearch_cutover_rate"),
            }
            for family in families
        }

    w = summary["WaldSPRT"]
    n = summary["NaiveWindow"]
    trap_recall_delta = w["trap"]["recall"] - n["trap"]["recall"]
    trap_p50_delta = n["trap"]["p50_ms"] - w["trap"]["p50_ms"]
    fa_fp_delta = n["false_alarm"]["fp"] - w["false_alarm"]["fp"]
    fa_p50_delta = n["false_alarm"]["p50_ms"] - w["false_alarm"]["p50_ms"]
    ttd_eval_delta = n["trap"]["ttd_evals"] - w["trap"]["ttd_evals"]

    lines.append(
        f"WaldSPRT trap-mean Recall@10={w['trap']['recall']:.3f}, p50={w['trap']['p50_ms']:.3f} ms, "
        f"detector fire={100.0 * w['trap']['fire']:.1f}%, "
        f"time-to-detect={w['trap']['ttd_evals']:.1f} evals / {w['trap']['ttd_hops']:.1f} hops."
    )
    lines.append(
        f"NaiveWindow trap-mean Recall@10={n['trap']['recall']:.3f}, p50={n['trap']['p50_ms']:.3f} ms, "
        f"detector fire={100.0 * n['trap']['fire']:.1f}%, "
        f"time-to-detect={n['trap']['ttd_evals']:.1f} evals / {n['trap']['ttd_hops']:.1f} hops."
    )
    lines.append(
        f"False-alarm FP cutover: WaldSPRT {100.0 * w['false_alarm']['fp']:.2f}% vs "
        f"NaiveWindow {100.0 * n['false_alarm']['fp']:.2f}%; "
        f"uncorrelated detector fire WaldSPRT {100.0 * w['false_alarm']['fire']:.1f}% vs "
        f"NaiveWindow {100.0 * n['false_alarm']['fire']:.1f}%; "
        f"uncorrelated p50 WaldSPRT {w['false_alarm']['p50_ms']:.3f} ms vs "
        f"NaiveWindow {n['false_alarm']['p50_ms']:.3f} ms."
    )
    lines.append(
        "Time-to-detect is averaged only over queries where the detector itself fired. "
        "WaldSPRT uses the v4 first-window rule (W=24) and then stops observing, so a low "
        "trap fire rate means most trap queries fall through to the hard work-budget backstop."
    )

    fire_delta = n["trap"]["fire"] - w["trap"]["fire"]
    wald_wins: list[str] = []
    naive_wins: list[str] = []
    if trap_recall_delta > 0.005:
        wald_wins.append(f"trap recall +{trap_recall_delta:.3f}")
    elif trap_recall_delta < -0.005:
        naive_wins.append(f"trap recall +{-trap_recall_delta:.3f}")
    if trap_p50_delta > 0.05:
        wald_wins.append(f"trap p50 {trap_p50_delta:.3f} ms faster")
    elif trap_p50_delta < -0.05:
        naive_wins.append(f"trap p50 {-trap_p50_delta:.3f} ms faster")
    if fa_fp_delta > 0.02:
        wald_wins.append(f"false-alarm FP {100.0 * fa_fp_delta:.2f} pp lower")
    elif fa_fp_delta < -0.02:
        naive_wins.append(f"false-alarm FP {100.0 * -fa_fp_delta:.2f} pp lower")
    if fa_p50_delta > 0.15:
        wald_wins.append(f"uncorrelated p50 {fa_p50_delta:.3f} ms faster")
    elif fa_p50_delta < -0.15:
        naive_wins.append(f"uncorrelated p50 {-fa_p50_delta:.3f} ms faster")
    # TTD is conditional on detector fire. Do not credit a detector that rarely fires
    # with a faster detect time; fire rate is the detection metric.
    if fire_delta > 0.05:
        naive_wins.append(f"trap detector fire {100.0 * fire_delta:.1f} pp higher")
    elif fire_delta < -0.05:
        wald_wins.append(f"trap detector fire {100.0 * -fire_delta:.1f} pp higher")
    elif ttd_eval_delta > 5.0:
        wald_wins.append(f"time-to-detect {ttd_eval_delta:.1f} evals earlier")
    elif ttd_eval_delta < -5.0:
        naive_wins.append(f"time-to-detect {-ttd_eval_delta:.1f} evals earlier")
    fa_fire_delta = n["false_alarm"]["fire"] - w["false_alarm"]["fire"]
    if fa_fire_delta > 0.05:
        wald_wins.append(
            f"uncorrelated detector fire {100.0 * fa_fire_delta:.1f} pp lower"
        )
    elif fa_fire_delta < -0.05:
        naive_wins.append(
            f"uncorrelated detector fire {100.0 * -fa_fire_delta:.1f} pp lower"
        )

    if not wald_wins and not naive_wins:
        verdict = (
            "Honest verdict: NaiveWindow matches WaldSPRT on this suite. "
            "Recall, trap latency, false-alarm rate, detector fire rate, and "
            "time-to-detect sit inside a tight band, so the sequential test is not "
            "buying a measurable systems win over the fixed-window 5% rule."
        )
    elif wald_wins and not naive_wins:
        verdict = "Honest verdict: WaldSPRT beats NaiveWindow on " + ", ".join(wald_wins) + "."
    elif naive_wins and not wald_wins:
        verdict = (
            "Honest verdict: NaiveWindow beats WaldSPRT on "
            + ", ".join(naive_wins)
            + ". WaldSPRT does not win this ablation."
        )
    else:
        verdict = (
            "Honest verdict: mixed result. WaldSPRT wins on "
            + (", ".join(wald_wins) if wald_wins else "no listed metric")
            + "; NaiveWindow wins on "
            + (", ".join(naive_wins) if naive_wins else "no listed metric")
            + ". Neither detector dominates recall, latency, false-alarm rate, and time-to-detect together."
        )
    lines.append(verdict)
    b = summary["BudgetOnly"]
    u = summary["UpfrontOnly"]
    lines.append(
        f"BudgetOnly trap-mean Recall@10={b['trap']['recall']:.3f}, p50={b['trap']['p50_ms']:.3f} ms. "
        f"UpfrontOnly trap-mean Recall@10={u['trap']['recall']:.3f}, p50={u['trap']['p50_ms']:.3f} ms."
    )
    return lines


def run_v5_benchmark(
    ablation_n: int = 50_000,
    ablation_q: int = 50,
    scale_q: int = 30,
    dim: int = 384,
    seed: int = 0,
    scale_ns: tuple[int, ...] = SCALING_NS,
    ablation_ef_construction: int = 200,
    scale_ef_construction: int = 128,
    ef_search: int = 100,
    m: int = 16,
    k: int = 10,
    sidecar_kind: str = "binary",
    rerank_k: int = 4000,
    policies: tuple[str, ...] = TRIGGER_POLICIES,
    ablation_cells: tuple[tuple[str, str, float], ...] = ABLATION_CELLS,
    scale_selectivities: tuple[float, ...] = SCALING_SELECTIVITIES,
    scale_regimes: tuple[str, ...] = SCALING_REGIMES,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    ablation = run_trigger_ablation(
        n_vectors=ablation_n,
        dim=dim,
        n_queries=ablation_q,
        k=k,
        m=m,
        ef_construction=ablation_ef_construction,
        ef_search=ef_search,
        seed=seed,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
        policies=policies,
        cells=ablation_cells,
    )
    scaling = run_scaling_curve(
        ns=scale_ns,
        dim=dim,
        n_queries=scale_q,
        k=k,
        m=m,
        ef_construction=scale_ef_construction,
        ef_search=ef_search,
        seed=seed,
        selectivities=scale_selectivities,
        regimes=scale_regimes,
        sidecar_kind=sidecar_kind,
        rerank_k=rerank_k,
    )
    wall = time.perf_counter() - t0
    verdict = _ablation_verdict(ablation)
    return {
        "meta": {
            "version": "v5",
            "dim": dim,
            "seed": seed,
            "k": k,
            "m": m,
            "ef_search": ef_search,
            "ablation_n": ablation_n,
            "ablation_q": ablation_q,
            "ablation_ef_construction": ablation_ef_construction,
            "scale_q": scale_q,
            "scale_ns": list(scale_ns),
            "scale_ef_construction": scale_ef_construction,
            "n_vectors": ablation_n,
            "n_queries": ablation_q,
            "ef_construction": ablation_ef_construction,
            "wall_seconds": wall,
            "build_seconds": float(ablation["meta"]["build_seconds"])
            + float(sum(block["meta"]["build_seconds"] for block in scaling["by_n"].values())),
            "timing_boundary": TIMING_BOUNDARY,
            "sidecar_kind": sidecar_kind,
            "rerank_k": rerank_k,
        },
        "trigger_ablation": ablation,
        "scaling_curve": scaling,
        "verdict": verdict,
    }


__all__ = [
    "ABLATION_CELLS",
    "SCALING_METHODS",
    "SCALING_NS",
    "SCALING_REGIMES",
    "SCALING_SELECTIVITIES",
    "V5_EXACT_SCAN_THRESHOLD",
    "run_scaling_curve",
    "run_trigger_ablation",
    "run_v5_benchmark",
]
