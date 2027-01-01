"""Immutable per-run benchmark archives under benchmarks/runs/."""

from __future__ import annotations

import csv
import json
import os
import platform
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

CSV_COLUMNS = (
    "dataset",
    "predicate_type",
    "regime",
    "selectivity",
    "method",
    "recall_at_10",
    "p50_ms",
    "p95_ms",
    "p99_ms",
    "mean_dist_evals",
    "p99_dist_evals",
    "sprt_cutover_rate",
    "budget_cutover_rate",
    "ram_bytes",
    "ram_ratio",
)

V5_CSV_COLUMNS = (
    "experiment",
    "n_vectors",
    "dataset",
    "predicate_type",
    "regime",
    "family",
    "selectivity",
    "method",
    "recall_at_10",
    "p50_ms",
    "p99_ms",
    "cpu_p50_ms",
    "cpu_p99_ms",
    "cpu_mean_ms",
    "mean_dist_evals",
    "false_positive_cutover_rate",
    "detector_fire_rate",
    "time_to_detect_hops",
    "time_to_detect_evals",
    "midsearch_cutover_rate",
    "ram_bytes",
    "ram_ratio_vs_graph",
    "ram_ratio_vs_graph_fp32",
    "speedup_vs_exact",
    "speedup_vs_bitset",
    "disk_raw_bytes",
    "disk_compressed_bytes",
    "disk_ratio_vs_plain_hnsw_raw",
    "disk_ratio_vs_fp32_raw",
)

V7_CSV_COLUMNS = (
    "experiment",
    "n_vectors",
    "dataset",
    "predicate_type",
    "regime",
    "selectivity",
    "method",
    "recall_at_10",
    "p50_ms",
    "p99_ms",
    "cpu_p50_ms",
    "cpu_p99_ms",
    "cpu_mean_ms",
    "mean_dist_evals",
    "ram_bytes",
    "ram_ratio_vs_graph",
    "ram_ratio_vs_graph_fp32",
    "disk_raw_bytes",
    "disk_compressed_bytes",
    "disk_ratio_vs_plain_hnsw_raw",
    "disk_ratio_vs_fp32_raw",
)

V8_CSV_COLUMNS = V7_CSV_COLUMNS
V9_CSV_COLUMNS = V7_CSV_COLUMNS
V10_CSV_COLUMNS = V7_CSV_COLUMNS

V11_CSV_COLUMNS = (
    "experiment",
    "n_vectors",
    "dim",
    "k",
    "recall_tier",
    "method",
    "achieved",
    "min_recall",
    "mean_recall",
    "p50_ms",
    "cpu_p50_ms",
    "speedup_vs_exact",
    "build_wall_s",
    "ivf_build_wall_s",
    "ram_bytes",
    "disk_raw_bytes",
    "disk_compressed_bytes",
    "disk_ratio_vs_fp32_raw",
    "config",
    "winner",
)

V12_CSV_COLUMNS = (
    "scale",
    "n_vectors",
    "dim",
    "scenario",
    "variant",
    "recall_tier",
    "method",
    "mean_selectivity",
    "mean_n_match",
    "filter_p50_ms",
    "filter_p95_ms",
    "filter_p99_ms",
    "recall_at_10",
    "min_recall",
    "p50_ms",
    "p95_ms",
    "p99_ms",
    "cpu_p50_ms",
    "cpu_p99_ms",
    "e2e_p50_ms",
    "build_wall_s",
    "ivf_build_wall_s",
    "ram_bytes",
    "disk_raw_bytes",
    "disk_compressed_bytes",
    "disk_ratio_vs_fp32_raw",
    "route_mode",
    "winner",
)

V6_CSV_COLUMNS = (
    "experiment",
    "n_vectors",
    "dataset",
    "predicate_type",
    "regime",
    "selectivity",
    "method",
    "recall_at_10",
    "p50_ms",
    "p99_ms",
    "cpu_p50_ms",
    "cpu_p99_ms",
    "cpu_mean_ms",
    "mean_dist_evals",
    "ram_bytes",
    "ram_ratio_vs_graph",
    "ram_ratio_vs_graph_fp32",
    "disk_raw_bytes",
    "disk_compressed_bytes",
    "disk_ratio_vs_plain_hnsw_raw",
    "disk_ratio_vs_fp32_raw",
)


def git_sha() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, text=True
        )
        return out.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def cpu_model() -> str:
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    return platform.processor() or platform.machine() or "unknown"


def cpu_simd_flags() -> dict[str, Any]:
    flags: set[str] = set()
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lower().startswith("flags"):
                flags = set(line.split(":", 1)[1].split())
                break
    wanted = {
        "avx2": "avx2" in flags,
        "avx512f": "avx512f" in flags,
        "avx512": any(item.startswith("avx512") for item in flags),
        "fma": "fma" in flags,
        "popcnt": "popcnt" in flags,
    }
    lscpu_model = cpu_model()
    try:
        out = subprocess.check_output(["lscpu"], stderr=subprocess.DEVNULL, text=True)
        for line in out.splitlines():
            if line.lower().startswith("model name"):
                lscpu_model = line.split(":", 1)[1].strip()
                break
    except (OSError, subprocess.CalledProcessError):
        out = ""
    return {
        "cpu_model": lscpu_model,
        "simd": wanted,
        "lscpu_flags_present": sorted(flags),
    }


def ram_total_bytes() -> int:
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("MemTotal:"):
                parts = line.split()
                return int(parts[1]) * 1024
    return int(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES"))


def _pkg_version(name: str) -> str:
    try:
        mod = __import__(name)
        return str(getattr(mod, "__version__", "unknown"))
    except ImportError:
        return "missing"


def collect_v5_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    meta = results.get("meta", {})
    ablation = results.get("trigger_ablation", {}).get("meta", {})
    scaling = results.get("scaling_curve", {})
    per_n = []
    for block in scaling.get("by_n", {}).values():
        bm = block.get("meta", {})
        per_n.append(
            {
                "n_vectors": bm.get("n_vectors"),
                "dim": bm.get("dim"),
                "n_queries": bm.get("n_queries"),
                "M": bm.get("m"),
                "efConstruction": bm.get("ef_construction"),
                "efSearch": bm.get("ef_search"),
                "unfiltered_recall": bm.get("unfiltered_recall"),
                "build_time_s": bm.get("build_seconds"),
                "build_wall_s": bm.get("build_wall_s", bm.get("build_seconds")),
                "build_cpu_s": bm.get("build_cpu_s"),
                "atlas_k": bm.get("atlas_k"),
            }
        )
    return {
        "git_sha": git_sha(),
        "version": version,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "random_seed": meta.get("seed"),
        "ablation": {
            "n_vectors": ablation.get("n_vectors"),
            "dim": ablation.get("dim"),
            "n_queries": ablation.get("n_queries"),
            "unfiltered_recall": ablation.get("unfiltered_recall"),
            "build_time_s": ablation.get("build_seconds"),
            "build_wall_s": ablation.get("build_wall_s", ablation.get("build_seconds")),
            "build_cpu_s": ablation.get("build_cpu_s"),
            "atlas_bytes": ablation.get("atlas_bytes"),
            "sidecar_bytes": ablation.get("sidecar_bytes"),
            "M": ablation.get("m"),
            "efConstruction": ablation.get("ef_construction"),
            "efSearch": ablation.get("ef_search"),
        },
        "scaling": per_n,
        "hnsw_params": {
            "ablation": {
                "M": ablation.get("m"),
                "efConstruction": ablation.get("ef_construction"),
                "efSearch": ablation.get("ef_search"),
            },
            "scaling": {
                "M": meta.get("m"),
                "efConstruction": meta.get("scale_ef_construction"),
                "efSearch": meta.get("ef_search"),
            },
        },
        "cpu_model": cpu_model(),
        "ram_total_bytes": ram_total_bytes(),
        "python_version": sys.version.split()[0],
        "numpy_version": _pkg_version("numpy"),
        "pyroaring_version": _pkg_version("pyroaring"),
        "build_time_s": float(meta.get("build_seconds") or 0.0),
        "build_wall_s": float(meta.get("build_seconds") or 0.0),
        "build_cpu_s": float(
            (results.get("trigger_ablation", {}).get("meta", {}) or {}).get("build_cpu_s") or 0.0
        )
        + float(
            sum(
                float(block.get("meta", {}).get("build_cpu_s") or 0.0)
                for block in scaling.get("by_n", {}).values()
            )
        ),
        "total_wall_time_s": float(meta.get("wall_seconds") or 0.0),
        "storage": {
            "ablation": results.get("trigger_ablation", {}).get("storage", {}),
            "scaling": {
                n_key: block.get("storage", {})
                for n_key, block in scaling.get("by_n", {}).items()
            },
        },
    }


def collect_v6_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    meta = results.get("meta", {})
    datasets = []
    for name, block in results.get("datasets", {}).items():
        dmeta = block.get("meta", {})
        datasets.append(
            {
                "name": name,
                "n_vectors": dmeta.get("n_vectors"),
                "dim": dmeta.get("dim"),
                "n_queries": dmeta.get("n_queries"),
                "unfiltered_recall": dmeta.get("unfiltered_recall"),
                "build_time_s": dmeta.get("build_seconds"),
                "build_wall_s": dmeta.get("build_wall_s", dmeta.get("build_seconds")),
                "build_cpu_s": dmeta.get("build_cpu_s"),
                "atlas_k": dmeta.get("atlas_k"),
                "source": dmeta.get("source") or {},
            }
        )
    real = meta.get("real_embedding") or {}
    return {
        "git_sha": git_sha(),
        "version": version,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "random_seed": meta.get("seed"),
        "datasets": datasets,
        "hnsw_params": {
            "M": meta.get("m"),
            "efConstruction": meta.get("ef_construction"),
            "efSearch": meta.get("ef_search"),
        },
        "cpu_model": cpu_model(),
        "ram_total_bytes": ram_total_bytes(),
        "python_version": sys.version.split()[0],
        "numpy_version": _pkg_version("numpy"),
        "pyroaring_version": _pkg_version("pyroaring"),
        "build_time_s": float(meta.get("build_seconds") or 0.0),
        "build_wall_s": float(meta.get("build_seconds") or 0.0),
        "build_cpu_s": float(
            sum(float(d.get("build_cpu_s") or 0.0) for d in datasets)
        ),
        "total_wall_time_s": float(meta.get("wall_seconds") or 0.0),
        "real_embedding": {
            "dataset_name": real.get("dataset_name"),
            "source_url": real.get("source_url"),
            "sha256": real.get("sha256"),
            "file_bytes": real.get("file_bytes"),
            "n_vectors": real.get("n_vectors"),
            "dim": real.get("dim"),
            "n_queries": real.get("n_queries"),
            "source_train_count": real.get("source_train_count"),
            "source_test_count": real.get("source_test_count"),
            "source_dim": real.get("source_dim"),
            "ok": real.get("ok"),
            "error": real.get("error"),
        },
        "storage": {
            name: block.get("storage", {})
            for name, block in results.get("datasets", {}).items()
        },
    }


def collect_v7_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    meta = results.get("meta", {})
    scaling = results.get("scaling_curve", {})
    per_n = []
    for n_key, block in scaling.get("by_n", {}).items():
        bm = block.get("meta", {})
        per_n.append(
            {
                "n_vectors": bm.get("n_vectors", int(n_key) if str(n_key).isdigit() else n_key),
                "dim": bm.get("dim"),
                "n_queries": bm.get("n_queries"),
                "M": bm.get("m"),
                "efConstruction": bm.get("ef_construction"),
                "efSearch": bm.get("ef_search"),
                "unfiltered_recall": bm.get("unfiltered_recall"),
                "build_time_s": bm.get("build_seconds"),
                "build_wall_s": bm.get("build_wall_s", bm.get("build_seconds")),
                "build_cpu_s": bm.get("build_cpu_s"),
                "sidecar_build_seconds": bm.get("sidecar_build_seconds"),
                "sidecar_build_cpu_s": bm.get("sidecar_build_cpu_s"),
            }
        )
    real = meta.get("real_embedding") or {}
    probe = results.get("million_probe") or {}
    pmeta = probe.get("meta", {})
    datasets = []
    real_block = results.get("real_public")
    if real_block is not None:
        dmeta = real_block.get("meta", {})
        datasets.append(
            {
                "name": dmeta.get("dataset"),
                "n_vectors": dmeta.get("n_vectors"),
                "dim": dmeta.get("dim"),
                "n_queries": dmeta.get("n_queries"),
                "unfiltered_recall": dmeta.get("unfiltered_recall"),
                "build_wall_s": dmeta.get("build_wall_s", dmeta.get("build_seconds")),
                "build_cpu_s": dmeta.get("build_cpu_s"),
                "source": dmeta.get("source") or {},
            }
        )
    return {
        "git_sha": git_sha(),
        "version": version,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "random_seed": meta.get("seed"),
        "scaling": per_n,
        "datasets": datasets,
        "hnsw_params": {
            "M": meta.get("m"),
            "efConstruction_50k": meta.get("ef_construction"),
            "efConstruction_scale": meta.get("scale_ef_construction"),
            "efSearch": meta.get("ef_search"),
        },
        "cpu_model": cpu_model(),
        "ram_total_bytes": ram_total_bytes(),
        "python_version": sys.version.split()[0],
        "numpy_version": _pkg_version("numpy"),
        "pyroaring_version": _pkg_version("pyroaring"),
        "build_time_s": float(meta.get("build_seconds") or 0.0),
        "build_wall_s": float(meta.get("build_seconds") or 0.0),
        "build_cpu_s": float(
            sum(float(item.get("build_cpu_s") or 0.0) for item in per_n)
            + float((real_block or {}).get("meta", {}).get("build_cpu_s") or 0.0)
            + float(pmeta.get("build_cpu_s") or 0.0)
        ),
        "total_wall_time_s": float(meta.get("wall_seconds") or 0.0),
        "real_embedding": {
            "dataset_name": real.get("dataset_name"),
            "source_url": real.get("source_url"),
            "sha256": real.get("sha256"),
            "file_bytes": real.get("file_bytes"),
            "n_vectors": real.get("n_vectors"),
            "dim": real.get("dim"),
            "n_queries": real.get("n_queries"),
            "source_train_count": real.get("source_train_count"),
            "source_test_count": real.get("source_test_count"),
            "source_dim": real.get("source_dim"),
            "ok": real.get("ok"),
            "error": real.get("error"),
        },
        "million_probe": {
            "n_vectors": pmeta.get("n_vectors"),
            "dim": pmeta.get("dim"),
            "n_queries": pmeta.get("n_queries"),
            "hnsw_built": pmeta.get("hnsw_built"),
            "sidecar_build_seconds": pmeta.get("sidecar_build_seconds"),
            "sidecar_build_cpu_s": pmeta.get("sidecar_build_cpu_s"),
        },
        "storage": {
            "scaling": {
                n_key: block.get("storage", {})
                for n_key, block in scaling.get("by_n", {}).items()
            },
            "real_public": (real_block or {}).get("storage", {}),
            "million_probe": probe.get("storage", {}),
        },
        "crossover": {
            "budget_win_cells": (results.get("crossover") or {}).get("budget_win_cells"),
            "quant_graph_win_cells": (results.get("crossover") or {}).get("quant_graph_win_cells"),
            "n_cells": (results.get("crossover") or {}).get("n_cells"),
        },
    }


def collect_v8_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    meta = results.get("meta", {})
    scaling = results.get("scaling_curve", {})
    per_n = []
    for n_key, block in scaling.get("by_n", {}).items():
        bm = block.get("meta", {})
        per_n.append(
            {
                "n_vectors": bm.get("n_vectors", int(n_key) if str(n_key).isdigit() else n_key),
                "dim": bm.get("dim"),
                "n_queries": bm.get("n_queries"),
                "M": bm.get("m"),
                "efConstruction": bm.get("ef_construction"),
                "efSearch": bm.get("ef_search"),
                "unfiltered_recall": bm.get("unfiltered_recall"),
                "build_time_s": bm.get("build_seconds"),
                "build_wall_s": bm.get("build_wall_s", bm.get("build_seconds")),
                "build_cpu_s": bm.get("build_cpu_s"),
            }
        )
    real = meta.get("real_embedding") or {}
    million = results.get("million_crossover") or {}
    mmeta = million.get("meta", {})
    datasets = []
    real_block = results.get("real_public")
    if real_block is not None:
        dmeta = real_block.get("meta", {})
        datasets.append(
            {
                "name": dmeta.get("dataset"),
                "n_vectors": dmeta.get("n_vectors"),
                "dim": dmeta.get("dim"),
                "n_queries": dmeta.get("n_queries"),
                "unfiltered_recall": dmeta.get("unfiltered_recall"),
                "build_wall_s": dmeta.get("build_wall_s", dmeta.get("build_seconds")),
                "build_cpu_s": dmeta.get("build_cpu_s"),
                "source": dmeta.get("source") or {},
            }
        )
    return {
        "git_sha": git_sha(),
        "version": version,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "random_seed": meta.get("seed"),
        "scaling": per_n,
        "datasets": datasets,
        "hnsw_params": {
            "M": meta.get("m"),
            "efConstruction_50k": meta.get("ef_construction"),
            "efConstruction_scale": meta.get("scale_ef_construction"),
            "efSearch": meta.get("ef_search"),
        },
        "cpu_model": cpu_model(),
        "ram_total_bytes": ram_total_bytes(),
        "python_version": sys.version.split()[0],
        "numpy_version": _pkg_version("numpy"),
        "pyroaring_version": _pkg_version("pyroaring"),
        "compiled": True,
        "c99_compile_flags": meta.get("c99_compile_flags"),
        "build_time_s": float(meta.get("build_seconds") or 0.0),
        "build_wall_s": float(meta.get("build_seconds") or 0.0),
        "build_cpu_s": float(
            sum(float(item.get("build_cpu_s") or 0.0) for item in per_n)
            + float((real_block or {}).get("meta", {}).get("build_cpu_s") or 0.0)
            + float(mmeta.get("build_cpu_s") or 0.0)
        ),
        "total_wall_time_s": float(meta.get("wall_seconds") or 0.0),
        "real_embedding": {
            "dataset_name": real.get("dataset_name"),
            "source_url": real.get("source_url"),
            "sha256": real.get("sha256"),
            "file_bytes": real.get("file_bytes"),
            "n_vectors": real.get("n_vectors"),
            "dim": real.get("dim"),
            "n_queries": real.get("n_queries"),
            "source_train_count": real.get("source_train_count"),
            "source_test_count": real.get("source_test_count"),
            "source_dim": real.get("source_dim"),
            "ok": real.get("ok"),
            "error": real.get("error"),
        },
        "million_crossover": {
            "n_vectors": mmeta.get("n_vectors"),
            "dim": mmeta.get("dim"),
            "n_queries": mmeta.get("n_queries"),
            "M": mmeta.get("m"),
            "efConstruction": mmeta.get("ef_construction"),
            "efSearch": mmeta.get("ef_search"),
            "hnsw_built": mmeta.get("hnsw_built"),
            "build_wall_s": mmeta.get("build_wall_s"),
            "build_cpu_s": mmeta.get("build_cpu_s"),
            "unfiltered_recall": mmeta.get("unfiltered_recall"),
            "ram": (million.get("ram") or {}),
        },
        "storage": {
            "scaling": {
                n_key: block.get("storage", {})
                for n_key, block in scaling.get("by_n", {}).items()
            },
            "real_public": (real_block or {}).get("storage", {}),
            "million_crossover": million.get("storage", {}),
        },
        "crossover": {
            "budget_win_vs_upfront_above_floor": (results.get("crossover") or {}).get(
                "budget_win_vs_upfront_above_floor"
            ),
            "budget_win_vs_sq4_above_floor": (results.get("crossover") or {}).get(
                "budget_win_vs_sq4_above_floor"
            ),
            "million_budget_beats_upfront": (results.get("crossover") or {}).get(
                "million_budget_beats_upfront"
            ),
            "n_cells": (results.get("crossover") or {}).get("n_cells"),
        },
    }


def collect_v9_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    payload = collect_v8_metadata(results, version=version)
    meta = results.get("meta", {})
    isa = meta.get("isa") or {}
    cpu = cpu_simd_flags()
    payload["cpu_model"] = cpu.get("cpu_model") or payload.get("cpu_model")
    payload["cpu_simd"] = cpu.get("simd")
    payload["isa"] = isa
    payload["c99_compile_flags"] = meta.get("c99_compile_flags") or payload.get("c99_compile_flags")
    payload["fastscan_uses_avx2"] = isa.get("fastscan_uses_avx2")
    payload["isa_flag_names"] = isa.get("isa_flag_names")
    scaling = results.get("scaling_curve", {})
    payload["sidecar_build"] = {
        n_key: {
            "sidecar_build_seconds": block.get("meta", {}).get("sidecar_build_seconds"),
            "sidecar_build_cpu_s": block.get("meta", {}).get("sidecar_build_cpu_s"),
        }
        for n_key, block in scaling.get("by_n", {}).items()
    }
    return payload


def collect_v10_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    payload = collect_v9_metadata(results, version=version)
    meta = results.get("meta", {})
    payload["ivf_build_seconds"] = meta.get("ivf_build_seconds")
    payload["yield_budget"] = meta.get("yield_budget")
    payload["theta"] = meta.get("theta")
    scaling = results.get("scaling_curve", {})
    payload["ivf_build"] = {
        n_key: {
            "ivf_build_wall_s": block.get("meta", {}).get("ivf_build_wall_s"),
            "ivf_build_cpu_s": block.get("meta", {}).get("ivf_build_cpu_s"),
            "ivf_k_clusters": block.get("meta", {}).get("ivf_k_clusters"),
        }
        for n_key, block in scaling.get("by_n", {}).items()
    }
    million = results.get("million_crossover") or {}
    payload["million_ivf_build_wall_s"] = (million.get("meta") or {}).get("ivf_build_wall_s")
    return payload


def collect_v11_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    meta = results.get("meta", {})
    isa = meta.get("isa") or {}
    cpu = cpu_simd_flags()
    return {
        "git_sha": git_sha(),
        "version": version,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "random_seed": meta.get("seed"),
        "n_vectors": meta.get("n_vectors"),
        "n_vectors_2048": meta.get("n_vectors_2048"),
        "dims": meta.get("dims"),
        "ks": meta.get("ks"),
        "k_default": meta.get("k_default"),
        "k_sweep_dim": meta.get("k_sweep_dim"),
        "n_queries": meta.get("n_queries"),
        "hnsw_params": {
            "M": meta.get("m"),
            "efConstruction": meta.get("ef_construction"),
            "efSearch": meta.get("ef_search"),
        },
        "cpu_model": cpu.get("cpu_model") or cpu_model(),
        "cpu_simd": cpu.get("simd"),
        "ram_total_bytes": ram_total_bytes(),
        "python_version": sys.version.split()[0],
        "numpy_version": _pkg_version("numpy"),
        "pyroaring_version": _pkg_version("pyroaring"),
        "compiled": True,
        "c99_compile_flags": meta.get("c99_compile_flags"),
        "isa": isa,
        "fastscan_uses_avx2": isa.get("fastscan_uses_avx2"),
        "isa_flag_names": isa.get("isa_flag_names"),
        "total_wall_time_s": float(meta.get("wall_seconds") or 0.0),
        "disk_check": results.get("disk_check") or {},
        "recall_tiers": meta.get("recall_tiers"),
        "selectivities": meta.get("selectivities"),
        "regimes": meta.get("regimes"),
        "dataset": meta.get("dataset"),
        "predicate_type": meta.get("predicate_type"),
    }


def collect_v12_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    meta = results.get("meta", {})
    isa = meta.get("isa") or {}
    cpu = cpu_simd_flags()
    scales = []
    scenario_configs = {}
    for scale_key, scale in (results.get("scales") or {}).items():
        sm = scale.get("meta") or {}
        scales.append(
            {
                "scale": scale_key,
                "n_vectors": sm.get("n_vectors"),
                "dim": sm.get("dim"),
                "n_queries": sm.get("n_queries"),
                "hnsw_build_wall_s": sm.get("hnsw_build_wall_s"),
                "ivf_build_wall_s": sm.get("ivf_build_wall_s"),
            }
        )
        for scenario, block in (scale.get("scenarios") or {}).items():
            scenario_configs[f"{scale_key}/{scenario}"] = {
                "config": (block.get("meta") or {}).get("config"),
                "variants": (block.get("meta") or {}).get("variants"),
                "seed": (block.get("meta") or {}).get("seed"),
                "build_wall_s": (block.get("meta") or {}).get("build_wall_s"),
                "ivf_build_wall_s": (block.get("meta") or {}).get("ivf_build_wall_s"),
                "unfiltered_recall": (block.get("meta") or {}).get("unfiltered_recall"),
            }
    return {
        "git_sha": git_sha(),
        "version": version,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "random_seed": meta.get("seed"),
        "n_vectors": meta.get("n_vectors"),
        "dims": meta.get("dims"),
        "scenarios": meta.get("scenarios"),
        "n_queries": meta.get("n_queries"),
        "k": meta.get("k"),
        "hnsw_params": {
            "M": meta.get("m"),
            "efConstruction": meta.get("ef_construction"),
            "efSearch": meta.get("ef_search"),
        },
        "cpu_model": cpu.get("cpu_model") or cpu_model(),
        "cpu_simd": cpu.get("simd"),
        "ram_total_bytes": ram_total_bytes(),
        "python_version": sys.version.split()[0],
        "numpy_version": _pkg_version("numpy"),
        "pyroaring_version": _pkg_version("pyroaring"),
        "compiled": True,
        "c99_compile_flags": meta.get("c99_compile_flags"),
        "isa": isa,
        "fastscan_uses_avx2": isa.get("fastscan_uses_avx2"),
        "isa_flag_names": isa.get("isa_flag_names"),
        "total_wall_time_s": float(meta.get("wall_seconds") or 0.0),
        "recall_tiers": meta.get("recall_tiers"),
        "methods": meta.get("methods"),
        "run_200k_768": meta.get("run_200k_768"),
        "scales": scales,
        "scenario_configs": scenario_configs,
        "timing_boundary": meta.get("timing_boundary"),
    }


def collect_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
    if version == "v12" or results.get("meta", {}).get("version") == "v12":
        return collect_v12_metadata(results, version=version)
    if version == "v11" or results.get("meta", {}).get("version") == "v11":
        return collect_v11_metadata(results, version=version)
    if version == "v10" or results.get("meta", {}).get("version") == "v10":
        return collect_v10_metadata(results, version=version)
    if version == "v9" or results.get("meta", {}).get("version") == "v9":
        return collect_v9_metadata(results, version=version)
    if version == "v8" or results.get("meta", {}).get("version") == "v8":
        return collect_v8_metadata(results, version=version)
    if version == "v7" or results.get("meta", {}).get("version") == "v7":
        return collect_v7_metadata(results, version=version)
    if version == "v6" or results.get("meta", {}).get("version") == "v6":
        return collect_v6_metadata(results, version=version)
    if version == "v5" or results.get("meta", {}).get("version") == "v5":
        return collect_v5_metadata(results, version=version)
    meta = results.get("meta", {})
    datasets = []
    for name, block in results.get("datasets", {}).items():
        dmeta = block.get("meta", {})
        datasets.append(
            {
                "name": name,
                "n_vectors": dmeta.get("n_vectors"),
                "dim": dmeta.get("dim"),
                "n_queries": dmeta.get("n_queries"),
                "unfiltered_recall": dmeta.get("unfiltered_recall"),
                "build_time_s": dmeta.get("build_seconds"),
            }
        )
    build_time = float(
        sum(float(d.get("build_time_s") or 0.0) for d in datasets) or meta.get("build_seconds") or 0.0
    )
    return {
        "git_sha": git_sha(),
        "version": version,
        "timestamp_utc": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "datasets": datasets,
        "random_seed": meta.get("seed"),
        "hnsw_params": {
            "M": meta.get("m"),
            "efConstruction": meta.get("ef_construction"),
            "efSearch": meta.get("ef_search"),
        },
        "cpu_model": cpu_model(),
        "ram_total_bytes": ram_total_bytes(),
        "python_version": sys.version.split()[0],
        "numpy_version": _pkg_version("numpy"),
        "pyroaring_version": _pkg_version("pyroaring"),
        "build_time_s": build_time,
        "total_wall_time_s": float(meta.get("wall_seconds") or 0.0),
    }


def iter_v5_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    ablation = results["trigger_ablation"]
    am = ablation["meta"]
    ablation_storage = ablation.get("storage", {}).get("by_method", {})
    for cell in ablation["cells"].values():
        for policy, row in cell["policies"].items():
            disk = ablation_storage.get(policy, {})
            rows.append(
                {
                    "experiment": "trigger_ablation",
                    "n_vectors": am["n_vectors"],
                    "dataset": am["dataset"],
                    "predicate_type": am.get("predicate_type", "equality"),
                    "regime": cell["regime"],
                    "family": cell["family"],
                    "selectivity": cell["selectivity"],
                    "method": policy,
                    "recall_at_10": row["recall"],
                    "p50_ms": row["p50_ms"],
                    "p99_ms": row["p99_ms"],
                    "cpu_p50_ms": row.get("cpu_p50_ms", 0.0),
                    "cpu_p99_ms": row.get("cpu_p99_ms", 0.0),
                    "cpu_mean_ms": row.get("cpu_mean_ms", 0.0),
                    "mean_dist_evals": row["mean_dist_evals"],
                    "false_positive_cutover_rate": row.get("false_positive_cutover_rate", 0.0),
                    "detector_fire_rate": row.get("detector_fire_rate", 0.0),
                    "time_to_detect_hops": row.get("mean_time_to_detect_hops", 0.0),
                    "time_to_detect_evals": row.get("mean_time_to_detect_evals", 0.0),
                    "midsearch_cutover_rate": row.get("midsearch_cutover_rate", 0.0),
                    "ram_bytes": am.get("atlas_bytes", 0) + am.get("sidecar_bytes", 0),
                    "ram_ratio_vs_graph": "",
                    "ram_ratio_vs_graph_fp32": "",
                    "speedup_vs_exact": "",
                    "speedup_vs_bitset": "",
                    "disk_raw_bytes": disk.get("raw_bytes", ""),
                    "disk_compressed_bytes": disk.get("compressed_bytes", ""),
                    "disk_ratio_vs_plain_hnsw_raw": disk.get("ratio_vs_plain_hnsw_raw", ""),
                    "disk_ratio_vs_fp32_raw": disk.get("ratio_vs_fp32_raw", ""),
                }
            )
    scaling = results["scaling_curve"]
    for n_key, block in scaling["by_n"].items():
        ram = block["ram"]["by_method"]
        disk_by_method = block.get("storage", {}).get("by_method", {})
        speed = {(r["regime"], r["selectivity"]): r for r in block["speedups"]}
        for regime in scaling["meta"]["regimes"]:
            for sel in scaling["meta"]["selectivities"]:
                for method in scaling["meta"]["methods"]:
                    cell = block["cells"][regime][str(sel)][method]
                    info = ram[method]
                    disk = disk_by_method.get(method, {})
                    sp = speed.get((regime, sel), {})
                    rows.append(
                        {
                            "experiment": "scaling_curve",
                            "n_vectors": int(n_key),
                            "dataset": "hard_intrinsic",
                            "predicate_type": "equality",
                            "regime": regime,
                            "family": "scaling",
                            "selectivity": sel,
                            "method": method,
                            "recall_at_10": cell["recall"],
                            "p50_ms": cell["p50_ms"],
                            "p99_ms": cell["p99_ms"],
                            "cpu_p50_ms": cell.get("cpu_p50_ms", 0.0),
                            "cpu_p99_ms": cell.get("cpu_p99_ms", 0.0),
                            "cpu_mean_ms": cell.get("cpu_mean_ms", 0.0),
                            "mean_dist_evals": cell["mean_dist_evals"],
                            "false_positive_cutover_rate": "",
                            "detector_fire_rate": "",
                            "time_to_detect_hops": "",
                            "time_to_detect_evals": "",
                            "midsearch_cutover_rate": "",
                            "ram_bytes": info["bytes"],
                            "ram_ratio_vs_graph": info["ratio_vs_graph"],
                            "ram_ratio_vs_graph_fp32": info["ratio_vs_graph_fp32"],
                            "speedup_vs_exact": sp.get("speedup_vs_exact", "")
                            if method == "AtlasAdaptiveHNSW+QuantCutover"
                            else "",
                            "speedup_vs_bitset": sp.get("speedup_vs_bitset", "")
                            if method == "AtlasAdaptiveHNSW+QuantCutover"
                            else "",
                            "disk_raw_bytes": disk.get("raw_bytes", ""),
                            "disk_compressed_bytes": disk.get("compressed_bytes", ""),
                            "disk_ratio_vs_plain_hnsw_raw": disk.get("ratio_vs_plain_hnsw_raw", ""),
                            "disk_ratio_vs_fp32_raw": disk.get("ratio_vs_fp32_raw", ""),
                        }
                    )
    return rows


def iter_v6_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for dataset_name, block in results.get("datasets", {}).items():
        ram = block.get("ram", {}).get("by_method", {})
        disk_by_method = block.get("storage", {}).get("by_method", {})
        n_vectors = block.get("meta", {}).get("n_vectors")
        experiment = (
            "real_public" if dataset_name != "hard_intrinsic" else "occam_ablation"
        )
        for ptype in block["predicate_types"]:
            for regime in block["regimes"]:
                for sel in block["selectivities"]:
                    cell_block = block["cells"][ptype][regime][str(sel)]
                    for method in block["methods"]:
                        cell = cell_block[method]
                        info = ram.get(method, {})
                        disk = disk_by_method.get(method, {})
                        rows.append(
                            {
                                "experiment": experiment,
                                "n_vectors": n_vectors,
                                "dataset": dataset_name,
                                "predicate_type": ptype,
                                "regime": regime,
                                "selectivity": sel,
                                "method": method,
                                "recall_at_10": cell["recall"],
                                "p50_ms": cell["p50_ms"],
                                "p99_ms": cell["p99_ms"],
                                "cpu_p50_ms": cell.get("cpu_p50_ms", 0.0),
                                "cpu_p99_ms": cell.get("cpu_p99_ms", 0.0),
                                "cpu_mean_ms": cell.get("cpu_mean_ms", 0.0),
                                "mean_dist_evals": cell["mean_dist_evals"],
                                "ram_bytes": info.get("bytes", ""),
                                "ram_ratio_vs_graph": info.get("ratio", ""),
                                "ram_ratio_vs_graph_fp32": info.get(
                                    "ratio_graph_vectors", ""
                                ),
                                "disk_raw_bytes": disk.get("raw_bytes", ""),
                                "disk_compressed_bytes": disk.get("compressed_bytes", ""),
                                "disk_ratio_vs_plain_hnsw_raw": disk.get(
                                    "ratio_vs_plain_hnsw_raw", ""
                                ),
                                "disk_ratio_vs_fp32_raw": disk.get("ratio_vs_fp32_raw", ""),
                            }
                        )
    return rows


def _v7_cell_row(
    *,
    experiment: str,
    n_vectors,
    dataset: str,
    predicate_type: str,
    regime: str,
    selectivity,
    method: str,
    cell: dict[str, Any],
    ram: dict[str, Any],
    disk: dict[str, Any],
) -> dict[str, Any]:
    info = ram.get(method, {})
    return {
        "experiment": experiment,
        "n_vectors": n_vectors,
        "dataset": dataset,
        "predicate_type": predicate_type,
        "regime": regime,
        "selectivity": selectivity,
        "method": method,
        "recall_at_10": cell["recall"],
        "p50_ms": cell["p50_ms"],
        "p99_ms": cell["p99_ms"],
        "cpu_p50_ms": cell.get("cpu_p50_ms", 0.0),
        "cpu_p99_ms": cell.get("cpu_p99_ms", 0.0),
        "cpu_mean_ms": cell.get("cpu_mean_ms", 0.0),
        "mean_dist_evals": cell["mean_dist_evals"],
        "ram_bytes": info.get("bytes", ""),
        "ram_ratio_vs_graph": info.get("ratio", ""),
        "ram_ratio_vs_graph_fp32": info.get("ratio_graph_vectors", ""),
        "disk_raw_bytes": disk.get("raw_bytes", ""),
        "disk_compressed_bytes": disk.get("compressed_bytes", ""),
        "disk_ratio_vs_plain_hnsw_raw": disk.get("ratio_vs_plain_hnsw_raw", ""),
        "disk_ratio_vs_fp32_raw": disk.get("ratio_vs_fp32_raw", ""),
    }


def iter_v7_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    scaling = results.get("scaling_curve", {})
    for n_key, block in scaling.get("by_n", {}).items():
        ram = block.get("ram", {}).get("by_method", {})
        disk_by_method = block.get("storage", {}).get("by_method", {})
        n_vectors = block.get("meta", {}).get("n_vectors", n_key)
        for ptype in block["predicate_types"]:
            for regime in block["regimes"]:
                for sel in block["selectivities"]:
                    cell_block = block["cells"][ptype][regime][str(sel)]
                    for method in block["methods"]:
                        rows.append(
                            _v7_cell_row(
                                experiment="scaling_curve",
                                n_vectors=n_vectors,
                                dataset="hard_intrinsic",
                                predicate_type=ptype,
                                regime=regime,
                                selectivity=sel,
                                method=method,
                                cell=cell_block[method],
                                ram=ram,
                                disk=disk_by_method.get(method, {}),
                            )
                        )
    real = results.get("real_public")
    if real is not None:
        ram = real.get("ram", {}).get("by_method", {})
        disk_by_method = real.get("storage", {}).get("by_method", {})
        n_vectors = real.get("meta", {}).get("n_vectors")
        dataset_name = real.get("meta", {}).get("dataset", "glove-100-angular")
        for ptype in real["predicate_types"]:
            for regime in real["regimes"]:
                for sel in real["selectivities"]:
                    cell_block = real["cells"][ptype][regime][str(sel)]
                    for method in real["methods"]:
                        rows.append(
                            _v7_cell_row(
                                experiment="real_public",
                                n_vectors=n_vectors,
                                dataset=dataset_name,
                                predicate_type=ptype,
                                regime=regime,
                                selectivity=sel,
                                method=method,
                                cell=cell_block[method],
                                ram=ram,
                                disk=disk_by_method.get(method, {}),
                            )
                        )
    probe = results.get("million_probe")
    if probe is not None:
        ram = probe.get("ram", {}).get("by_method", {})
        disk_by_method = probe.get("storage", {}).get("by_method", {})
        pmeta = probe.get("meta", {})
        for sel, cell_block in probe.get("cells", {}).items():
            for method in probe.get("methods", []):
                rows.append(
                    _v7_cell_row(
                        experiment="million_probe",
                        n_vectors=pmeta.get("n_vectors"),
                        dataset=pmeta.get("dataset", "hard_intrinsic"),
                        predicate_type=pmeta.get("predicate_type", "equality"),
                        regime=pmeta.get("regime", "uncorrelated"),
                        selectivity=float(sel),
                        method=method,
                        cell=cell_block[method],
                        ram=ram,
                        disk=disk_by_method.get(method, {}),
                    )
                )
    return rows


def iter_v8_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    scaling = results.get("scaling_curve", {})
    for n_key, block in scaling.get("by_n", {}).items():
        ram = block.get("ram", {}).get("by_method", {})
        disk_by_method = block.get("storage", {}).get("by_method", {})
        n_vectors = block.get("meta", {}).get("n_vectors", n_key)
        for ptype in block["predicate_types"]:
            for regime in block["regimes"]:
                for sel in block["selectivities"]:
                    cell_block = block["cells"][ptype][regime][str(sel)]
                    for method in block["methods"]:
                        rows.append(
                            _v7_cell_row(
                                experiment="scaling_curve",
                                n_vectors=n_vectors,
                                dataset="hard_intrinsic",
                                predicate_type=ptype,
                                regime=regime,
                                selectivity=sel,
                                method=method,
                                cell=cell_block[method],
                                ram=ram,
                                disk=disk_by_method.get(method, {}),
                            )
                        )
    real = results.get("real_public")
    if real is not None:
        ram = real.get("ram", {}).get("by_method", {})
        disk_by_method = real.get("storage", {}).get("by_method", {})
        n_vectors = real.get("meta", {}).get("n_vectors")
        dataset_name = real.get("meta", {}).get("dataset", "glove-100-angular")
        for ptype in real["predicate_types"]:
            for regime in real["regimes"]:
                for sel in real["selectivities"]:
                    cell_block = real["cells"][ptype][regime][str(sel)]
                    for method in real["methods"]:
                        rows.append(
                            _v7_cell_row(
                                experiment="real_public",
                                n_vectors=n_vectors,
                                dataset=dataset_name,
                                predicate_type=ptype,
                                regime=regime,
                                selectivity=sel,
                                method=method,
                                cell=cell_block[method],
                                ram=ram,
                                disk=disk_by_method.get(method, {}),
                            )
                        )
    million = results.get("million_crossover")
    if million is not None:
        ram = million.get("ram", {}).get("by_method", {})
        disk_by_method = million.get("storage", {}).get("by_method", {})
        mmeta = million.get("meta", {})
        for ptype in million["predicate_types"]:
            for regime in million["regimes"]:
                for sel in million["selectivities"]:
                    cell_block = million["cells"][ptype][regime][str(sel)]
                    for method in million["methods"]:
                        rows.append(
                            _v7_cell_row(
                                experiment="million_crossover",
                                n_vectors=mmeta.get("n_vectors"),
                                dataset=mmeta.get("dataset", "hard_intrinsic"),
                                predicate_type=ptype,
                                regime=regime,
                                selectivity=sel,
                                method=method,
                                cell=cell_block[method],
                                ram=ram,
                                disk=disk_by_method.get(method, {}),
                            )
                        )
    return rows


def iter_v11_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    matrices = results.get("matrices") or {}
    for experiment, matrix in (
        ("d_recall", matrices.get("d_recall") or {}),
        ("k_recall", matrices.get("k_recall") or {}),
    ):
        cells = matrix.get("cells") or {}
        winners = matrix.get("winners") or {}
        for row_id, row in cells.items():
            ram = row.get("ram") or {}
            storage = row.get("storage") or {}
            for tier, by_method in (row.get("tiers") or {}).items():
                win = (winners.get(row_id) or {}).get(tier) or {}
                for method, point in by_method.items():
                    disk = storage.get(method) or {}
                    rows.append(
                        {
                            "experiment": experiment,
                            "n_vectors": row.get("n_vectors"),
                            "dim": row.get("dim"),
                            "k": row.get("k"),
                            "recall_tier": tier,
                            "method": method,
                            "achieved": point.get("achieved"),
                            "min_recall": point.get("min_recall"),
                            "mean_recall": point.get("mean_recall"),
                            "p50_ms": point.get("p50_ms"),
                            "cpu_p50_ms": point.get("cpu_p50_ms"),
                            "speedup_vs_exact": point.get("speedup_vs_exact"),
                            "build_wall_s": row.get("build_wall_s"),
                            "ivf_build_wall_s": row.get("ivf_build_wall_s"),
                            "ram_bytes": (ram.get(method) or {}).get("bytes", 0),
                            "disk_raw_bytes": disk.get("raw_bytes", 0),
                            "disk_compressed_bytes": disk.get("compressed_bytes", 0),
                            "disk_ratio_vs_fp32_raw": disk.get("ratio_vs_fp32_raw", 0.0),
                            "config": json.dumps(point.get("config") or {}, sort_keys=True),
                            "winner": win.get("method", ""),
                        }
                    )
            _ = row_id
    return rows


def iter_v12_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    winners = {
        (
            row["scale"],
            row["scenario"],
            row["variant"],
            str(row["recall_tier"]),
        ): row.get("winner", "")
        for row in results.get("winner_table") or []
    }
    for scale_key, scale in (results.get("scales") or {}).items():
        for scenario, block in (scale.get("scenarios") or {}).items():
            ram = (block.get("ram") or {}).get("by_method") or {}
            storage = (block.get("storage") or {}).get("by_method") or {}
            bmeta = block.get("meta") or {}
            for variant, vblock in (block.get("variants") or {}).items():
                filt = vblock.get("filter") or {}
                for tier, tblock in (vblock.get("tiers") or {}).items():
                    for method, cell in (tblock.get("methods") or {}).items():
                        disk = storage.get(method) or {}
                        rows.append(
                            {
                                "scale": scale_key,
                                "n_vectors": bmeta.get("n_vectors"),
                                "dim": bmeta.get("dim"),
                                "scenario": scenario,
                                "variant": variant,
                                "recall_tier": tier,
                                "method": method,
                                "mean_selectivity": filt.get("mean_selectivity"),
                                "mean_n_match": filt.get("mean_n_match"),
                                "filter_p50_ms": filt.get("p50_ms"),
                                "filter_p95_ms": filt.get("p95_ms"),
                                "filter_p99_ms": filt.get("p99_ms"),
                                "recall_at_10": cell.get("recall"),
                                "min_recall": cell.get("min_recall"),
                                "p50_ms": cell.get("p50_ms"),
                                "p95_ms": cell.get("p95_ms"),
                                "p99_ms": cell.get("p99_ms"),
                                "cpu_p50_ms": cell.get("cpu_p50_ms"),
                                "cpu_p99_ms": cell.get("cpu_p99_ms"),
                                "e2e_p50_ms": float(filt.get("p50_ms") or 0.0)
                                + float(cell.get("p50_ms") or 0.0),
                                "build_wall_s": bmeta.get("build_wall_s"),
                                "ivf_build_wall_s": bmeta.get("ivf_build_wall_s"),
                                "ram_bytes": (ram.get(method) or {}).get("bytes", 0),
                                "disk_raw_bytes": disk.get("raw_bytes", 0),
                                "disk_compressed_bytes": disk.get("compressed_bytes", 0),
                                "disk_ratio_vs_fp32_raw": disk.get("ratio_vs_fp32_raw", 0.0),
                                "route_mode": cell.get("route_mode", ""),
                                "winner": winners.get((scale_key, scenario, variant, str(tier)), ""),
                            }
                        )
    return rows


def iter_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
    if results.get("meta", {}).get("version") == "v12":
        return iter_v12_csv_rows(results)
    if results.get("meta", {}).get("version") == "v11":
        return iter_v11_csv_rows(results)
    if results.get("meta", {}).get("version") in ("v8", "v9", "v10") or "million_crossover" in results:
        return iter_v8_csv_rows(results)
    if results.get("meta", {}).get("version") == "v7" or "million_probe" in results:
        return iter_v7_csv_rows(results)
    if results.get("meta", {}).get("version") == "v6" or (
        "hard_intrinsic" in results and "real_public" in results
    ):
        return iter_v6_csv_rows(results)
    if results.get("meta", {}).get("version") == "v5" or "trigger_ablation" in results:
        return iter_v5_csv_rows(results)
    rows: list[dict[str, Any]] = []
    datasets = results.get("datasets")
    if not datasets:
        datasets = {"clustered": results}
    for dataset_name, block in datasets.items():
        ram = block.get("ram", {})
        ram_by_method = ram.get("by_method", {})
        for ptype in block["predicate_types"]:
            for regime in block["regimes"]:
                for sel in block["selectivities"]:
                    cell_block = block["cells"][ptype][regime][str(sel)]
                    for method in block["methods"]:
                        cell = cell_block[method]
                        cut = cell.get("cutover") or {}
                        method_ram = ram_by_method.get(method, {})
                        rows.append(
                            {
                                "dataset": dataset_name,
                                "predicate_type": ptype,
                                "regime": regime,
                                "selectivity": sel,
                                "method": method,
                                "recall_at_10": cell["recall"],
                                "p50_ms": cell["p50_ms"],
                                "p95_ms": cell.get("p95_ms", cell["p50_ms"]),
                                "p99_ms": cell["p99_ms"],
                                "mean_dist_evals": cell["mean_dist_evals"],
                                "p99_dist_evals": cell.get("p99_dist_evals", cell["mean_dist_evals"]),
                                "sprt_cutover_rate": cut.get("sprt_cutover", 0.0),
                                "budget_cutover_rate": cut.get("budget_cutover", 0.0),
                                "ram_bytes": method_ram.get("bytes", ram.get("plain_hnsw_bytes", 0)),
                                "ram_ratio": method_ram.get("ratio", 1.0),
                            }
                        )
    return rows


def allocate_run_dir(root: str | Path, version: str, day: str | None = None) -> Path:
    stamp = day or datetime.now(UTC).strftime("%Y%m%d")
    base = Path(root) / f"{version}_{stamp}"
    if not base.exists():
        base.mkdir(parents=True, exist_ok=False)
        return base
    suffix = datetime.now(UTC).strftime("%H%M%S")
    alt = Path(root) / f"{version}_{stamp}_{suffix}"
    n = 1
    while alt.exists():
        alt = Path(root) / f"{version}_{stamp}_{suffix}_{n}"
        n += 1
    alt.mkdir(parents=True, exist_ok=False)
    return alt


def write_run_archive(
    results: dict[str, Any],
    report_md: str,
    *,
    root: str | Path = "benchmarks/runs",
    version: str = "v4",
    day: str | None = None,
) -> Path:
    run_dir = allocate_run_dir(root, version, day=day)
    metadata = collect_metadata(results, version=version)
    (run_dir / "results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    rows = iter_csv_rows(results)
    if version == "v12" or results.get("meta", {}).get("version") == "v12":
        columns = V12_CSV_COLUMNS
    elif version == "v11" or results.get("meta", {}).get("version") == "v11":
        columns = V11_CSV_COLUMNS
    elif version in ("v7", "v8", "v9", "v10") or results.get("meta", {}).get("version") in (
        "v7",
        "v8",
        "v9",
        "v10",
    ):
        columns = V7_CSV_COLUMNS
    elif version == "v6" or results.get("meta", {}).get("version") == "v6":
        columns = V6_CSV_COLUMNS
    elif version == "v5" or results.get("meta", {}).get("version") == "v5":
        columns = V5_CSV_COLUMNS
    else:
        columns = CSV_COLUMNS
    with (run_dir / "results.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(columns))
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    (run_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (run_dir / "report.md").write_text(report_md, encoding="utf-8")
    if version == "v11" or results.get("meta", {}).get("version") == "v11":
        matrices = results.get("matrices") or {}
        (run_dir / "d_recall_matrix.json").write_text(
            json.dumps(matrices.get("d_recall") or {}, indent=2), encoding="utf-8"
        )
        (run_dir / "k_recall_matrix.json").write_text(
            json.dumps(matrices.get("k_recall") or {}, indent=2), encoding="utf-8"
        )
    if version == "v12" or results.get("meta", {}).get("version") == "v12":
        configs = {}
        for scale_key, scale in (results.get("scales") or {}).items():
            configs[scale_key] = {
                "meta": scale.get("meta"),
                "scenarios": {
                    name: {
                        "config": (block.get("meta") or {}).get("config"),
                        "variants": (block.get("meta") or {}).get("variants"),
                        "seed": (block.get("meta") or {}).get("seed"),
                    }
                    for name, block in (scale.get("scenarios") or {}).items()
                },
            }
        (run_dir / "scenario_configs.json").write_text(
            json.dumps(configs, indent=2), encoding="utf-8"
        )
        (run_dir / "winner_table.json").write_text(
            json.dumps(results.get("winner_table") or [], indent=2), encoding="utf-8"
        )
        (run_dir / "router_vs_static.json").write_text(
            json.dumps(
                {
                    scale_key: scale.get("router_vs_static")
                    for scale_key, scale in (results.get("scales") or {}).items()
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    return run_dir
