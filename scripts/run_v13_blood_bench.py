#!/usr/bin/env python3
"""Run native Blood VectorDB engines on exported v12 snapshots and archive metrics."""

from __future__ import annotations

import argparse
import csv
import json
import platform
import resource
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

from filtered_ann_lab.bench.archive import cpu_model, cpu_simd_flags
from filtered_ann_lab.bench.metrics import latency_percentiles_ms
from filtered_ann_lab.workloads.scenarios import SCENARIO_NAMES

ROOT = Path(__file__).resolve().parents[1]
V12_WINNERS = ROOT / "benchmarks" / "runs" / "v12_20270102" / "winner_table.json"
V12_RESULTS = ROOT / "benchmarks" / "runs" / "v12_20270102" / "results.json"
BLOOD_METHODS = ("BloodExact", "BloodQuant1Bit", "BloodAdaptive")
V12_COMPARE = (
    "ExactSIMD",
    "UpfrontQuantExactSIMD",
    "BudgetQuantHNSW",
    "MaskSwitchedIVF",
    "AdaptiveFilteredRouter",
)


def _percentiles(lat_ms: list[float]) -> tuple[float, float, float]:
    if not lat_ms:
        return 0.0, 0.0, 0.0
    arr = np.asarray(lat_ms, dtype=np.float64) / 1000.0
    return latency_percentiles_ms(arr.tolist())


def _cell(queries: list[dict[str, Any]]) -> dict[str, Any]:
    recalls = [float(q["recall"]) for q in queries]
    lats = [float(q["latency_ms"]) for q in queries]
    p50, p95, p99 = _percentiles(lats)
    return {
        "recall": float(np.mean(recalls) if recalls else 0.0),
        "min_recall": float(min(recalls) if recalls else 0.0),
        "p50_ms": p50,
        "p95_ms": p95,
        "p99_ms": p99,
        "n": len(queries),
        "mean_n_match": float(np.mean([q["n_match"] for q in queries]) if queries else 0.0),
    }


def _run_blood(binary: Path, snapshot: Path, out_json: Path) -> dict[str, Any]:
    out_json.parent.mkdir(parents=True, exist_ok=True)
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    t0 = time.perf_counter()
    proc = subprocess.run(
        [str(binary), "bench", str(snapshot), str(out_json)],
        check=False,
        capture_output=True,
        text=True,
    )
    wall = time.perf_counter() - t0
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    if proc.returncode != 0:
        raise RuntimeError(
            f"blood_vdb bench failed rc={proc.returncode}\n{proc.stdout}\n{proc.stderr}"
        )
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    payload["process_wall_s"] = wall
    payload["child_maxrss_kb"] = int(after.ru_maxrss)
    payload["child_user_s"] = float(after.ru_utime - before.ru_utime)
    payload["child_sys_s"] = float(after.ru_stime - before.ru_stime)
    cpu = payload["child_user_s"] + payload["child_sys_s"]
    payload["cpu_percent"] = 100.0 * cpu / wall if wall > 0 else 0.0
    return payload


def _v12_lookup(scale: str) -> dict[tuple[str, str, str], dict[str, Any]]:
    rows = json.loads(V12_WINNERS.read_text(encoding="utf-8"))
    out: dict[tuple[str, str, str], dict[str, Any]] = {}
    for row in rows:
        if row.get("scale") != scale:
            continue
        key = (row["scenario"], row["variant"], str(row["recall_tier"]))
        out[key] = row
    return out


def _v12_method_cells(scale: str) -> dict[tuple[str, str, str, str], dict[str, Any]]:
    raw = json.loads(V12_RESULTS.read_text(encoding="utf-8"))
    block = (raw.get("scales") or {}).get(scale) or {}
    found: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    scenarios = block.get("scenarios") or {}
    if not isinstance(scenarios, dict):
        return found
    for scenario, sblock in scenarios.items():
        variants = (sblock or {}).get("variants") or {}
        for variant, vblock in variants.items():
            tiers = (vblock or {}).get("tiers") or {}
            for tier, tblock in tiers.items():
                methods = (tblock or {}).get("methods") or {}
                for method, cell in methods.items():
                    found[(scenario, variant, str(tier), method)] = cell
    return found


def _group_by_variant(queries: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for q in queries:
        grouped.setdefault(str(q["variant"]), []).append(q)
    return grouped


def run_scale(
    *,
    binary: Path,
    data_dir: Path,
    archive_dir: Path,
    n_vectors: int,
    dim: int,
    n_queries: int,
    seed: int,
) -> dict[str, Any]:
    scale = f"n{n_vectors}_d{dim}"
    scale_dir = archive_dir / scale
    scale_dir.mkdir(parents=True, exist_ok=True)
    v12_winners = _v12_lookup(scale)
    v12_cells = _v12_method_cells(scale)
    rows: list[dict[str, Any]] = []
    scenario_blocks: dict[str, Any] = {}
    for name in SCENARIO_NAMES:
        snap = data_dir / f"{name}_n{n_vectors}_d{dim}.bvdb"
        raw_out = scale_dir / f"{name}.blood.json"
        print(f"[v13] bench {name} {scale}", flush=True)
        payload = _run_blood(binary, snap, raw_out)
        if int(payload["filter"]["mismatches"]) != 0:
            raise RuntimeError(f"filter mismatch on {name}: {payload['filter']['mismatches']}")
        filter_by_var = _group_by_variant(payload["filter"]["queries"])
        method_cells: dict[str, Any] = {}
        for method in BLOOD_METHODS:
            by_var = _group_by_variant(payload["methods"][method]["queries"])
            method_cells[method] = {}
            for variant, qs in by_var.items():
                cell = _cell(qs)
                fqs = filter_by_var.get(variant, [])
                fp50, fp95, fp99 = _percentiles([float(q["latency_ms"]) for q in fqs])
                cell["filter_p50_ms"] = fp50
                cell["filter_p95_ms"] = fp95
                cell["filter_p99_ms"] = fp99
                method_cells[method][variant] = cell
                v12 = v12_winners.get((name, variant, "0.98"), {})
                rows.append(
                    {
                        "scale": scale,
                        "scenario": name,
                        "variant": variant,
                        "method": method,
                        "mean_n_match": cell["mean_n_match"],
                        "filter_p50_ms": fp50,
                        "p50_ms": cell["p50_ms"],
                        "p95_ms": cell["p95_ms"],
                        "p99_ms": cell["p99_ms"],
                        "mean_recall": cell["recall"],
                        "min_recall": cell["min_recall"],
                        "v12_winner": v12.get("winner", ""),
                        "v12_winner_p50_ms": v12.get("winner_p50_ms", ""),
                        "v12_winner_min_recall": v12.get("winner_min_recall", ""),
                    }
                )
                for v12_method in V12_COMPARE:
                    src = v12_cells.get((name, variant, "0.98", v12_method), {})
                    rows.append(
                        {
                            "scale": scale,
                            "scenario": name,
                            "variant": variant,
                            "method": f"v12:{v12_method}",
                            "mean_n_match": cell["mean_n_match"],
                            "filter_p50_ms": v12.get("filter_p50_ms", ""),
                            "p50_ms": src.get("p50_ms", ""),
                            "p95_ms": src.get("p95_ms", ""),
                            "p99_ms": src.get("p99_ms", ""),
                            "mean_recall": src.get("recall", ""),
                            "min_recall": src.get("min_recall", ""),
                            "v12_winner": v12.get("winner", ""),
                            "v12_winner_p50_ms": v12.get("winner_p50_ms", ""),
                            "v12_winner_min_recall": v12.get("winner_min_recall", ""),
                        }
                    )
        scenario_blocks[name] = {
            "snapshot_bytes": snap.stat().st_size,
            "load_ms": payload["load_ms"],
            "peak_rss_bytes": payload["peak_rss_bytes"],
            "child_maxrss_kb": payload["child_maxrss_kb"],
            "cpu_percent": payload["cpu_percent"],
            "process_wall_s": payload["process_wall_s"],
            "filter_mismatches": payload["filter"]["mismatches"],
            "rerank_k": payload["rerank_k"],
            "methods": method_cells,
        }
    csv_path = scale_dir / "results.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    summary = {
        "scale": scale,
        "n_vectors": n_vectors,
        "dim": dim,
        "n_queries": n_queries,
        "seed": seed,
        "scenarios": scenario_blocks,
        "rows": rows,
    }
    (scale_dir / "results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def toolchain_meta() -> dict[str, Any]:
    blood = shutil.which("blood") or str(Path.home() / ".blood" / "bin" / "blood")
    version = subprocess.check_output([blood, "--version"], text=True).strip()
    clang = subprocess.check_output(["clang", "--version"], text=True).splitlines()[0]
    llvm = ""
    try:
        llvm = subprocess.check_output(["llvm-config", "--version"], text=True).strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        llvm = "llvm-config unavailable; clang reports " + clang
    repo = Path("/tmp/blood-repo")
    commit = ""
    tag = ""
    if repo.exists():
        commit = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        tag = subprocess.check_output(
            ["git", "-C", str(repo), "describe", "--tags", "--always"], text=True
        ).strip()
    return {
        "blood_version": version,
        "blood_repo_commit": commit,
        "blood_repo_describe": tag,
        "clang": clang,
        "llvm": llvm,
        "python": platform.python_version(),
        "platform": platform.platform(),
        "cpu_model": cpu_model(),
        "cpu_simd": cpu_simd_flags(),
        "hostname": platform.node(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=Path("/tmp/blood_vdb"))
    parser.add_argument("--data-dir", type=Path, default=ROOT / "data" / "v13_blood")
    parser.add_argument(
        "--archive-dir",
        type=Path,
        default=ROOT / "benchmarks" / "runs" / "v13_blood_vdb_20270102",
    )
    parser.add_argument("--n", type=int, default=100_000)
    parser.add_argument("--dim", type=int, default=768)
    parser.add_argument("--queries", type=int, default=12)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    args.archive_dir.mkdir(parents=True, exist_ok=True)
    summary = run_scale(
        binary=args.binary,
        data_dir=args.data_dir,
        archive_dir=args.archive_dir,
        n_vectors=args.n,
        dim=args.dim,
        n_queries=args.queries,
        seed=args.seed,
    )
    meta_path = args.archive_dir / "metadata.json"
    meta = {}
    if meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    meta.setdefault("scales", {})
    meta["scales"][summary["scale"]] = {
        "n_vectors": args.n,
        "dim": args.dim,
        "n_queries": args.queries,
        "seed": args.seed,
    }
    meta["toolchain"] = toolchain_meta()
    meta["v12_archive"] = "benchmarks/runs/v12_20270102"
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"scale": summary["scale"], "scenarios": list(summary["scenarios"])}, indent=2))


if __name__ == "__main__":
    main()
