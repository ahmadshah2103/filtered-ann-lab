"""v14: public filtered-ANN datasets and real external engine baselines."""

from __future__ import annotations

import csv
import json
import os
import platform
import resource
import time
from pathlib import Path
from typing import Any

import numpy as np

from filtered_ann_lab.bench.archive import cpu_model, cpu_simd_flags, git_sha
from filtered_ann_lab.bench.footprint import cpu_percentiles_ms, time_call_cpu
from filtered_ann_lab.bench.metrics import latency_percentiles_ms, recall_at_k
from filtered_ann_lab.c_kernels.loader import C99Engine, C99IvfEngine, compile_flags, isa_report
from filtered_ann_lab.index.adaptive_router import AdaptiveFilteredRouter, recall_safe_config
from filtered_ann_lab.index.c99_methods import (
    C99ExactSIMD,
    C99UpfrontQuantExactSIMD,
    C99UpfrontSQ4FastScan,
)
from filtered_ann_lab.index.external_engines import (
    AcornCliFiltered,
    FaissFlatIdSelector,
    FaissHnswIdSelector,
    FaissIvfIdSelector,
    HnswlibFiltered,
    QdrantNativeFiltered,
    UsearchOverfetchFiltered,
    find_acorn_binary,
    find_qdrant_binary,
)
from filtered_ann_lab.index.mask_switched import make_mask_switched
from filtered_ann_lab.index.rabitq import random_orthogonal
from filtered_ann_lab.workloads.v14_public import (
    PublicFilterQuery,
    build_dbpedia_regimes,
    build_yfcc_regimes,
    default_data_dir,
    load_dbpedia_100k,
    load_yfcc_100k,
    materialize_queries,
    qdrant_filter_from_spec,
)

V14_LAB_METHODS: tuple[str, ...] = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "UpfrontSQ4FastScan",
    "MaskSwitchedIVF",
    "AdaptiveFilteredRouter",
)
V14_RECALL_TIERS: tuple[float, ...] = (0.95, 0.98)
RUN_DIRNAME = "v14_public_external_20270102"


def _rss_mb() -> float:
    try:
        import psutil

        return float(psutil.Process(os.getpid()).memory_info().rss) / (1024.0 * 1024.0)
    except Exception:
        return float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) / 1024.0


def _cpu_percent() -> float:
    try:
        import psutil

        return float(psutil.cpu_percent(interval=0.05))
    except Exception:
        return 0.0


def _mean(values: list[float]) -> float:
    return float(sum(values) / len(values)) if values else 0.0


def _cell(recalls: list[float], lats: list[float], cpus: list[float]) -> dict[str, Any]:
    p50, p95, p99 = latency_percentiles_ms(lats)
    cpu_p50, cpu_p99, cpu_mean = cpu_percentiles_ms(cpus)
    return {
        "mean_recall": _mean(recalls),
        "min_recall": float(min(recalls) if recalls else 0.0),
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99,
        "cpu_p50_ms": cpu_p50,
        "cpu_p99_ms": cpu_p99,
        "cpu_mean_ms": cpu_mean,
        "n": len(recalls),
    }


def _truths(exact: C99ExactSIMD, queries: list[PublicFilterQuery], k: int) -> list[np.ndarray]:
    out = []
    for sq in queries:
        ids, _, _ = exact.search(sq.query, sq.matching_ids, k=k)
        out.append(ids)
    return out


def _eval_lab_method(method, queries, truths, k: int) -> dict[str, Any]:
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    if queries:
        method.search(queries[0].query, queries[0].matching_ids, k=k)
    for sq, truth in zip(queries, truths, strict=True):
        (pred, _, _), dt, cpu_dt = time_call_cpu(
            lambda sq=sq: method.search(sq.query, sq.matching_ids, k=k)
        )
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
    return _cell(recalls, lats, cpus)


def _eval_external(engine, queries, truths, k: int) -> dict[str, Any]:
    recalls: list[float] = []
    lats: list[float] = []
    cpus: list[float] = []
    if queries:
        engine.search(queries[0].query, queries[0].matching_ids, k=k)
    for sq, truth in zip(queries, truths, strict=True):
        (pred, _, _), dt, cpu_dt = time_call_cpu(
            lambda sq=sq: engine.search(sq.query, sq.matching_ids, k=k)
        )
        recalls.append(recall_at_k(pred, truth, k=k))
        lats.append(dt)
        cpus.append(cpu_dt)
    return _cell(recalls, lats, cpus)


def _filter_cell(queries: list[PublicFilterQuery]) -> dict[str, Any]:
    # Matching ids are already materialized; measure a cheap mask rebuild as the
    # shared filter-eval proxy used by every ID-selector engine.
    lats: list[float] = []
    cpus: list[float] = []
    n = 0
    for sq in queries:
        n = max(n, int(sq.matching_ids.max()) + 1 if sq.matching_ids.size else 1)

        def _rebuild(sq=sq, n=n):
            mask = np.zeros(n, dtype=np.uint8)
            if sq.matching_ids.size:
                mask[sq.matching_ids] = 1
            return mask

        _, dt, cpu_dt = time_call_cpu(_rebuild)
        lats.append(dt)
        cpus.append(cpu_dt)
    p50, p95, p99 = latency_percentiles_ms(lats)
    return {
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99,
        "mean_n_match": _mean([float(sq.n_match) for sq in queries]),
        "mean_selectivity": _mean([sq.selectivity for sq in queries]),
        "min_n_match": int(min((sq.n_match for sq in queries), default=0)),
        "max_n_match": int(max((sq.n_match for sq in queries), default=0)),
    }


def _lab_configs(dim: int, n: int, target: float) -> dict[str, dict[str, Any]]:
    return {
        "ExactSIMD": {"name": "exact"},
        "UpfrontQuantExactSIMD": recall_safe_config(
            "UpfrontQuantExactSIMD", {"rerank_k": 4000}, target, n_vectors=n
        ),
        "UpfrontSQ4FastScan": recall_safe_config(
            "UpfrontSQ4FastScan", {"rerank_k": 400}, target, n_vectors=n
        ),
        "MaskSwitchedIVF": recall_safe_config(
            "MaskSwitchedIVF", {"rerank_k": 400, "yield_budget": 0}, target, n_vectors=n
        ),
        "AdaptiveFilteredRouter": {"target_recall": target, "dim": dim, "n": n},
    }


def _apply_lab(methods: dict[str, Any], configs: dict[str, dict[str, Any]], target: float) -> None:
    methods["UpfrontQuantExactSIMD"].rerank_k = int(configs["UpfrontQuantExactSIMD"]["rerank_k"])
    methods["UpfrontSQ4FastScan"].rerank_k = int(configs["UpfrontSQ4FastScan"]["rerank_k"])
    methods["MaskSwitchedIVF"].rerank_k = int(configs["MaskSwitchedIVF"]["rerank_k"])
    methods["MaskSwitchedIVF"].yield_budget = 0
    methods["AdaptiveFilteredRouter"].set_target(target_recall=target)


def _rabitq_ablation(vectors: np.ndarray, queries: list[PublicFilterQuery], k: int) -> dict[str, Any]:
    dim = int(vectors.shape[1])
    rotation = random_orthogonal(dim, seed=0)
    rotated = np.ascontiguousarray(vectors @ rotation.T, dtype=np.float32)
    plain = C99Engine(vectors, build_graph=False)
    rot_engine = C99Engine(rotated, build_graph=False)
    plain_scan = C99UpfrontQuantExactSIMD(plain, rerank_k=4000)
    rot_scan = C99UpfrontQuantExactSIMD(rot_engine, rerank_k=4000)
    exact = C99ExactSIMD(plain)
    sweep = (40, 100, 400, 1000, 4000)
    rows = []
    truths = _truths(exact, queries, k)
    for rerank in sweep:
        plain_r: list[float] = []
        rot_r: list[float] = []
        for sq, truth in zip(queries, truths, strict=True):
            pred, _, _ = plain_scan.search(sq.query, sq.matching_ids, k=k, rerank_k=rerank)
            plain_r.append(recall_at_k(pred, truth, k=k))
            q_rot = np.ascontiguousarray(sq.query @ rotation.T, dtype=np.float32)
            pred_r, _, _ = rot_scan.search(q_rot, sq.matching_ids, k=k, rerank_k=rerank)
            rot_r.append(recall_at_k(pred_r, truth, k=k))
        rows.append(
            {
                "rerank_k": rerank,
                "plain_mean_recall": _mean(plain_r),
                "plain_min_recall": float(min(plain_r) if plain_r else 0.0),
                "rotated_mean_recall": _mean(rot_r),
                "rotated_min_recall": float(min(rot_r) if rot_r else 0.0),
            }
        )

    def _min_r(key_mean: str, key_min: str, target: float) -> int | None:
        for row in rows:
            if row[key_mean] + 1e-12 >= target and row[key_min] + 1e-12 >= target:
                return int(row["rerank_k"])
        return None

    return {
        "n_queries": len(queries),
        "sweep": rows,
        "plain_min_rerank_r98": _min_r("plain_mean_recall", "plain_min_recall", 0.98),
        "rotated_min_rerank_r98": _min_r("rotated_mean_recall", "rotated_min_recall", 0.98),
        "plain_min_rerank_r100": _min_r("plain_mean_recall", "plain_min_recall", 1.0),
        "rotated_min_rerank_r100": _min_r("rotated_mean_recall", "rotated_min_recall", 1.0),
    }


def _try_import_versions() -> dict[str, str]:
    versions = {}
    for name in ("faiss", "hnswlib", "usearch", "numpy", "pyarrow"):
        try:
            mod = __import__(name)
            versions[name] = str(getattr(mod, "__version__", "present"))
        except ImportError:
            versions[name] = "missing"
    qbin = find_qdrant_binary()
    versions["qdrant_binary"] = str(qbin) if qbin else "missing"
    if qbin:
        try:
            import subprocess

            versions["qdrant_version"] = subprocess.check_output(
                [str(qbin), "--version"], text=True
            ).strip()
        except Exception as exc:
            versions["qdrant_version"] = f"error:{exc}"
    acorn = find_acorn_binary()
    versions["acorn_binary"] = str(acorn) if acorn else "missing"
    return versions


def _run_dataset(
    dataset,
    regimes: list[dict[str, Any]],
    *,
    n_queries: int,
    k: int,
    seed: int,
    work_dir: Path,
    enable_qdrant: bool,
    enable_acorn: bool,
) -> dict[str, Any]:
    vectors = dataset.vectors
    n, dim = vectors.shape
    print(f"[v14] {dataset.name}: N={n} D={dim} regimes={len(regimes)} Q={n_queries}", flush=True)
    query_map = materialize_queries(dataset, regimes, n_queries=n_queries, seed=seed)
    rss0 = _rss_mb()
    engine = C99Engine(vectors, build_graph=False)
    ivf = C99IvfEngine(vectors, seed=seed)
    exact = C99ExactSIMD(engine)
    lab = {
        "ExactSIMD": exact,
        "UpfrontQuantExactSIMD": C99UpfrontQuantExactSIMD(engine, rerank_k=4000),
        "UpfrontSQ4FastScan": C99UpfrontSQ4FastScan(engine, rerank_k=400),
        "MaskSwitchedIVF": make_mask_switched(ivf, rerank_k=400, yield_budget=0),
    }
    lab["AdaptiveFilteredRouter"] = AdaptiveFilteredRouter(
        lab, dim=dim, n_vectors=n, k=k, target_recall=0.98
    )
    builds = {
        "lab_sidecar_s": float(engine.sidecar_build_wall_s),
        "lab_ivf_s": float(ivf.build_wall_s),
    }
    disk = {
        "fp32_bytes": int(vectors.nbytes),
        "lab_1bit_sidecar_bytes": int(engine.binary_nbytes()),
        "lab_ivf_bytes": int(ivf.index_nbytes()),
    }

    external: dict[str, Any] = {}
    notes: list[str] = []
    try:
        faiss_flat = FaissFlatIdSelector(vectors)
        external[faiss_flat.name] = faiss_flat
        builds[faiss_flat.name] = faiss_flat.build_wall_s
    except Exception as exc:
        notes.append(f"FAISS Flat unavailable: {exc}")
    try:
        faiss_ivf = FaissIvfIdSelector(vectors, nprobe=32)
        external[faiss_ivf.name] = faiss_ivf
        builds[faiss_ivf.name] = faiss_ivf.build_wall_s
        faiss_ivf64 = FaissIvfIdSelector.__new__(FaissIvfIdSelector)
        faiss_ivf64.faiss = faiss_ivf.faiss
        faiss_ivf64.vectors = faiss_ivf.vectors
        faiss_ivf64.index = faiss_ivf.index
        faiss_ivf64.nlist = faiss_ivf.nlist
        faiss_ivf64.nprobe = 64
        faiss_ivf64.n = faiss_ivf.n
        faiss_ivf64.build_wall_s = 0.0
        faiss_ivf64.name = "FAISS-IVF-IDSelector-nprobe64"
        external[faiss_ivf64.name] = faiss_ivf64
        builds[faiss_ivf64.name] = 0.0
    except Exception as exc:
        notes.append(f"FAISS IVF unavailable: {exc}")
    try:
        faiss_hnsw = FaissHnswIdSelector(vectors)
        external[faiss_hnsw.name] = faiss_hnsw
        builds[faiss_hnsw.name] = faiss_hnsw.build_wall_s
    except Exception as exc:
        notes.append(f"FAISS HNSW unavailable: {exc}")
    try:
        hnsw = HnswlibFiltered(vectors)
        external[hnsw.name] = hnsw
        builds[hnsw.name] = hnsw.build_wall_s
    except Exception as exc:
        notes.append(f"hnswlib unavailable: {exc}")
    try:
        usearch = UsearchOverfetchFiltered(vectors)
        external[usearch.name] = usearch
        builds[usearch.name] = usearch.build_wall_s
        notes.append(
            "usearch 2.26.6 Python search() has no native predicate; v14 uses over-fetch then keep matches."
        )
    except Exception as exc:
        notes.append(f"usearch unavailable: {exc}")

    qdrant = None
    qbin = find_qdrant_binary() if enable_qdrant else None
    if qbin is not None:
        try:
            qdrant = QdrantNativeFiltered(
                vectors,
                dataset.payload_rows,
                binary=qbin,
                work_dir=work_dir / f"qdrant_{dataset.name}",
                collection=dataset.name.replace("-", "_")[:40],
            )
            qdrant.start()
            qdrant.build()
            builds[qdrant.name] = qdrant.build_wall_s
            disk["qdrant_bytes"] = qdrant.disk_bytes()
        except Exception as exc:
            notes.append(f"Qdrant native binary failed: {exc}")
            if qdrant is not None:
                qdrant.close()
            qdrant = None
    else:
        notes.append("Qdrant native binary not found; skipped.")

    acorn_engines: list[AcornCliFiltered] = []
    acorn_bin = find_acorn_binary() if enable_acorn else None
    if acorn_bin is not None:
        for gamma in (1, 12):
            try:
                acorn = AcornCliFiltered(
                    vectors,
                    binary=acorn_bin,
                    work_dir=work_dir / f"acorn_{dataset.name}_g{gamma}",
                    gamma=gamma,
                )
                acorn.build()
                acorn_engines.append(acorn)
                builds[acorn.name] = acorn.build_wall_s
                disk[f"{acorn.name}_bytes"] = acorn.disk_bytes()
            except Exception as exc:
                notes.append(f"{'ACORN-1' if gamma == 1 else 'ACORN-gamma'} failed: {exc}")
    else:
        notes.append("ACORN CLI binary not found; skipped.")

    peak_rss = max(rss0, _rss_mb())
    cpu_pct = _cpu_percent()
    regime_results = []
    # Ablation on the first medium/whale regime with enough queries.
    ablation_queries: list[PublicFilterQuery] = []

    for regime in regimes:
        queries = query_map[regime["name"]]
        if not ablation_queries and regime["band"] in ("medium", "whale"):
            ablation_queries = queries
        truths = _truths(exact, queries, k)
        filter_stats = _filter_cell(queries)
        methods_out: dict[str, Any] = {}
        for target in V14_RECALL_TIERS:
            configs = _lab_configs(dim, n, target)
            _apply_lab(lab, configs, target)
            for name in V14_LAB_METHODS:
                cell = _eval_lab_method(lab[name], queries, truths, k)
                methods_out.setdefault(name, {})[f"R{target:.2f}"] = cell
        for name, eng in external.items():
            methods_out[name] = {"search": _eval_external(eng, queries, truths, k)}
        if qdrant is not None:
            recalls: list[float] = []
            lats: list[float] = []
            cpus: list[float] = []
            qfilter = qdrant_filter_from_spec(regime["spec"])
            qdrant.search_filtered(queries[0].query, qfilter, k=k)
            for sq, truth in zip(queries, truths, strict=True):
                (pred, _, _), dt, cpu_dt = time_call_cpu(
                    lambda sq=sq, qfilter=qfilter: qdrant.search_filtered(sq.query, qfilter, k=k)
                )
                recalls.append(recall_at_k(pred, truth, k=k))
                lats.append(dt)
                cpus.append(cpu_dt)
            methods_out[qdrant.name] = {
                "search": _cell(recalls, lats, cpus),
                "includes_native_filter": True,
            }
        for acorn in acorn_engines:
            recalls = []
            lats = []
            cpus = []
            mask = np.zeros(n, dtype=np.uint8)
            for sq, truth in zip(queries, truths, strict=True):
                mask.fill(0)
                if sq.matching_ids.size:
                    mask[sq.matching_ids] = 1
                query_mask = mask.copy()
                (pred, _, _), dt, cpu_dt = time_call_cpu(
                    lambda sq=sq, query_mask=query_mask, acorn=acorn: acorn.search_mask(
                        sq.query, query_mask, k=k
                    )
                )
                recalls.append(recall_at_k(pred, truth, k=k))
                lats.append(dt)
                cpus.append(cpu_dt)
            methods_out[acorn.name] = {"search": _cell(recalls, lats, cpus)}
        peak_rss = max(peak_rss, _rss_mb())
        print(
            f"[v14] {dataset.name} regime {regime['name']} sel={regime['selectivity']:.4f} done",
            flush=True,
        )
        regime_results.append(
            {
                "name": regime["name"],
                "predicate_type": regime["predicate_type"],
                "band": regime["band"],
                "selectivity": regime["selectivity"],
                "n_match": regime["n_match"],
                "spec": regime["spec"],
                "filter": filter_stats,
                "methods": methods_out,
            }
        )

    ablation = None
    if ablation_queries:
        ablation = _rabitq_ablation(vectors, ablation_queries, k)

    if qdrant is not None:
        qdrant.close()
    for acorn in acorn_engines:
        acorn.close()

    serial_regimes = []
    for regime in regimes:
        serial_regimes.append(
            {
                "name": regime["name"],
                "predicate_type": regime["predicate_type"],
                "band": regime["band"],
                "selectivity": regime["selectivity"],
                "n_match": regime["n_match"],
                "spec": regime["spec"],
            }
        )

    return {
        "manifest": dataset.manifest,
        "n": n,
        "dim": dim,
        "n_queries": n_queries,
        "k": k,
        "regimes": serial_regimes,
        "results": regime_results,
        "builds": builds,
        "disk": disk,
        "peak_rss_mb": peak_rss,
        "cpu_percent": cpu_pct,
        "notes": notes,
        "rabitq_rotation_ablation": ablation,
    }


def run_v14_benchmark(
    *,
    data_dir: str | Path | None = None,
    n_queries: int = 16,
    k: int = 10,
    seed: int = 0,
    work_dir: str | Path | None = None,
    enable_qdrant: bool = True,
    enable_acorn: bool = True,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    root = Path(data_dir) if data_dir is not None else default_data_dir()
    scratch = Path(work_dir) if work_dir is not None else Path("/tmp/v14_bench")
    scratch.mkdir(parents=True, exist_ok=True)
    dbpedia = load_dbpedia_100k(root)
    yfcc = load_yfcc_100k(root)
    dbpedia_regimes = build_dbpedia_regimes(dbpedia)
    yfcc_regimes = build_yfcc_regimes(yfcc)
    datasets = {
        dbpedia.name: _run_dataset(
            dbpedia,
            dbpedia_regimes,
            n_queries=n_queries,
            k=k,
            seed=seed,
            work_dir=scratch,
            enable_qdrant=enable_qdrant,
            enable_acorn=enable_acorn,
        ),
        yfcc.name: _run_dataset(
            yfcc,
            yfcc_regimes,
            n_queries=n_queries,
            k=k,
            seed=seed,
            work_dir=scratch,
            enable_qdrant=enable_qdrant,
            enable_acorn=enable_acorn,
        ),
    }
    wall = time.perf_counter() - t0
    hardware = {
        "cpu_model": cpu_model(),
        "simd": cpu_simd_flags(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "c99_flags": compile_flags(),
        "isa": isa_report(),
        "versions": _try_import_versions(),
    }
    return {
        "meta": {
            "version": "v14",
            "git_sha": git_sha(),
            "seed": seed,
            "k": k,
            "n_queries": n_queries,
            "wall_seconds": wall,
            "timing_boundary": (
                "Lab methods, FAISS IDSelector, hnswlib, usearch, and ACORN receive the same "
                "precomputed matching-id set; filter mask rebuild is timed separately. Qdrant "
                "native uses payload filters equivalent to the same predicate and therefore "
                "includes Qdrant's own filter evaluation plus HTTP localhost overhead."
            ),
        },
        "hardware": hardware,
        "datasets": datasets,
        "verdict": _verdict(datasets),
    }


def _best_cell(method_block: dict[str, Any]) -> dict[str, Any]:
    if "search" in method_block:
        return method_block["search"]
    if "R0.98" in method_block:
        return method_block["R0.98"]
    return next(iter(method_block.values()))


def _verdict(datasets: dict[str, Any]) -> list[str]:
    lines = []
    for name, block in datasets.items():
        wins: dict[str, int] = {}
        for regime in block["results"]:
            best_name = None
            best_p50 = 1e18
            for method, payload in regime["methods"].items():
                cell = _best_cell(payload)
                if cell["min_recall"] + 1e-12 >= 0.98 and cell["p50_ms"] < best_p50:
                    best_p50 = cell["p50_ms"]
                    best_name = method
            if best_name:
                wins[best_name] = wins.get(best_name, 0) + 1
        ranked = ", ".join(f"{k} {v}" for k, v in sorted(wins.items(), key=lambda kv: -kv[1]))
        lines.append(f"{name}: recall-holding p50 wins by method: {ranked or 'none'}")
    return lines


def render_v14_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    hw = results["hardware"]
    lines = [
        "# Filtered ANN Lab — v14 Public Datasets & External Engines",
        "",
        (
            f"Head-to-head filtered ANN on real public datasets. Q={meta['n_queries']}, "
            f"k={meta['k']}, seed={meta['seed']}. Wall **{meta['wall_seconds']:.2f}s**."
        ),
        "",
        f"CPU `{hw['cpu_model']}`. Versions: `{json.dumps(hw['versions'])}`.",
        "",
        meta["timing_boundary"],
        "",
    ]
    for item in results.get("verdict", []):
        lines.append(f"- {item}")
    lines.append("")
    for ds_name, block in results["datasets"].items():
        man = block["manifest"]
        lines.extend(
            [
                f"## {ds_name}",
                "",
                f"Source: {man.get('source')}",
                f"License: {man.get('license')}",
                f"N={block['n']}, D={block['dim']}, Q={block['n_queries']}.",
                f"Peak RSS **{block['peak_rss_mb']:.1f} MB**. CPU% sample **{block['cpu_percent']:.1f}**.",
                "",
                "### Builds (s)",
                "",
            ]
        )
        for key, val in block["builds"].items():
            lines.append(f"- `{key}`: {val:.3f}")
        lines.extend(["", "### Notes", ""])
        for note in block.get("notes") or []:
            lines.append(f"- {note}")
        ablation = block.get("rabitq_rotation_ablation")
        if ablation:
            lines.extend(
                [
                    "",
                    "### RaBitQ-style rotation ablation (1-bit)",
                    "",
                    (
                        f"Min rerank R for min-recall ≥0.98: plain **{ablation['plain_min_rerank_r98']}**, "
                        f"rotated **{ablation['rotated_min_rerank_r98']}**. "
                        f"For 1.000: plain **{ablation['plain_min_rerank_r100']}**, "
                        f"rotated **{ablation['rotated_min_rerank_r100']}**."
                    ),
                    "",
                    "| rerank R | plain mean/min | rotated mean/min |",
                    "|---:|---|---|",
                ]
            )
            for row in ablation["sweep"]:
                lines.append(
                    f"| {row['rerank_k']} | {row['plain_mean_recall']:.3f}/{row['plain_min_recall']:.3f} | "
                    f"{row['rotated_mean_recall']:.3f}/{row['rotated_min_recall']:.3f} |"
                )
        lines.extend(
            [
                "",
                "### Per-regime Recall@10 / p50 ms",
                "",
                "| Regime | Band | sel | Filter p50 | Method | mean R | min R | ANN p50 | p95 | p99 |",
                "|---|---|---:|---:|---|---:|---:|---:|---:|---:|",
            ]
        )
        for regime in block["results"]:
            for method, payload in regime["methods"].items():
                cell = _best_cell(payload)
                lines.append(
                    f"| `{regime['name']}` | {regime['band']} | {regime['selectivity']:.4f} | "
                    f"{regime['filter']['p50_ms']:.3f} | {method} | {cell['mean_recall']:.3f} | "
                    f"{cell['min_recall']:.3f} | {cell['p50_ms']:.3f} | {cell['p95_ms']:.3f} | "
                    f"{cell['p99_ms']:.3f} |"
                )
        lines.append("")
    return "\n".join(lines) + "\n"


def write_v14_archive(results: dict[str, Any], report_md: str, root: Path) -> Path:
    run_dir = root / RUN_DIRNAME
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "raw_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    (run_dir / "hardware.json").write_text(
        json.dumps(results["hardware"], indent=2), encoding="utf-8"
    )
    manifests = {name: block["manifest"] for name, block in results["datasets"].items()}
    (run_dir / "dataset_manifests.json").write_text(json.dumps(manifests, indent=2), encoding="utf-8")
    (run_dir / "report.md").write_text(report_md, encoding="utf-8")
    csv_path = run_dir / "summary.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=[
                "dataset",
                "regime",
                "band",
                "selectivity",
                "method",
                "mean_recall",
                "min_recall",
                "p50_ms",
                "p95_ms",
                "p99_ms",
                "filter_p50_ms",
            ],
        )
        writer.writeheader()
        for ds_name, block in results["datasets"].items():
            for regime in block["results"]:
                for method, payload in regime["methods"].items():
                    cell = _best_cell(payload)
                    writer.writerow(
                        {
                            "dataset": ds_name,
                            "regime": regime["name"],
                            "band": regime["band"],
                            "selectivity": f"{regime['selectivity']:.6f}",
                            "method": method,
                            "mean_recall": f"{cell['mean_recall']:.6f}",
                            "min_recall": f"{cell['min_recall']:.6f}",
                            "p50_ms": f"{cell['p50_ms']:.6f}",
                            "p95_ms": f"{cell['p95_ms']:.6f}",
                            "p99_ms": f"{cell['p99_ms']:.6f}",
                            "filter_p50_ms": f"{regime['filter']['p50_ms']:.6f}",
                        }
                    )
    return run_dir
