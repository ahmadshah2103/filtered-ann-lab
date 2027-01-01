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


def collect_metadata(results: dict[str, Any], version: str) -> dict[str, Any]:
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


def iter_csv_rows(results: dict[str, Any]) -> list[dict[str, Any]]:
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
    with (run_dir / "results.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(CSV_COLUMNS))
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    (run_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (run_dir / "report.md").write_text(report_md, encoding="utf-8")
    return run_dir
