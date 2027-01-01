#!/usr/bin/env python3
"""Publication figures loaded only from immutable benchmarks/runs archives."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RUNS = ROOT / "benchmarks" / "runs"
DEFAULT_OUT = ROOT / "docs" / "figures"

METHOD_COLORS = {
    "ExactSIMD": "#4C78A8",
    "BitsetHNSW": "#F58518",
    "RACORN1": "#54A24B",
    "BudgetQuantHNSW": "#E45756",
    "AtlasBudgetQuantHNSW": "#B279A2",
    "AtlasAdaptiveHNSW+QuantCutover": "#72B7B2",
    "CostBoundedAdaptiveHNSW+Teleport+QuantCutover": "#FF9DA6",
    "PostFilterHNSW": "#9D755D",
    "ACORN1": "#BAB0AC",
}


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _save(fig: plt.Figure, out_dir: Path, stem: str) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for ext in ("png", "svg"):
        path = out_dir / f"{stem}.{ext}"
        fig.savefig(path, dpi=300, bbox_inches="tight")
        written.append(path)
    plt.close(fig)
    return written


def _pareto_from_v6(results: dict[str, Any]) -> list[dict[str, Any]]:
    hard = results.get("hard_intrinsic") or next(iter(results.get("datasets", {}).values()))
    return list(hard.get("pareto", []))


def _pareto_from_v4(results: dict[str, Any]) -> list[dict[str, Any]]:
    hard = results.get("datasets", {}).get("hard_intrinsic", results)
    rows = []
    for row in hard.get("pareto", []):
        rows.append(row)
    return rows


def plot_pareto(runs_root: Path, out_dir: Path) -> list[Path]:
    v6_path = runs_root / "v6_20270101" / "results.json"
    v4_path = runs_root / "v4_20270101" / "results.json"
    series: list[tuple[str, list[dict[str, Any]]]] = []
    if v4_path.is_file():
        series.append(("v4 hard_intrinsic", _pareto_from_v4(_load_json(v4_path))))
    if v6_path.is_file():
        v6 = _load_json(v6_path)
        series.append(("v6 hard_intrinsic", _pareto_from_v6(v6)))
        real = v6.get("real_public")
        if real:
            series.append((f"v6 {real['meta']['dataset']}", list(real.get("pareto", []))))
    if not series:
        raise FileNotFoundError("no v4/v6 results.json found for pareto figure")

    keep = (
        "ExactSIMD",
        "BitsetHNSW",
        "RACORN1",
        "BudgetQuantHNSW",
        "AtlasBudgetQuantHNSW",
        "AtlasAdaptiveHNSW+QuantCutover",
        "CostBoundedAdaptiveHNSW+Teleport+QuantCutover",
    )
    markers = {
        "v4 hard_intrinsic": "s",
        "v6 hard_intrinsic": "o",
    }
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.8), sharey=True)
    seen_methods: set[str] = set()
    seen_series: set[str] = set()
    for ax, metric, title in (
        (axes[0], "p50_ms", "Recall@10 vs p50 latency"),
        (axes[1], "p99_ms", "Recall@10 vs p99 latency"),
    ):
        for label, rows in series:
            marker = markers.get(label, "^")
            for row in rows:
                method = row["method"]
                if method not in keep:
                    continue
                ax.scatter(
                    row[metric],
                    row["recall"],
                    s=52,
                    marker=marker,
                    color=METHOD_COLORS.get(method, "#333333"),
                    alpha=0.9,
                    edgecolors="black",
                    linewidths=0.3,
                )
                if metric == "p50_ms" and method not in seen_methods:
                    ax.scatter(
                        [],
                        [],
                        s=52,
                        marker="o",
                        color=METHOD_COLORS.get(method, "#333333"),
                        edgecolors="black",
                        linewidths=0.3,
                        label=method,
                    )
                    seen_methods.add(method)
            if metric == "p50_ms" and label not in seen_series:
                ax.scatter(
                    [],
                    [],
                    s=52,
                    marker=marker,
                    color="#666666",
                    edgecolors="black",
                    linewidths=0.3,
                    label=label,
                )
                seen_series.add(label)
        ax.set_xlabel(f"{metric.replace('_ms', '')} latency (ms)")
        ax.set_title(title)
        ax.grid(True, alpha=0.3)
        ax.set_ylim(0.88, 1.01)
    axes[0].set_ylabel("Recall@10")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0.18, 1, 1))
    return _save(fig, out_dir, "pareto_recall_latency")


def plot_scaling(runs_root: Path, out_dir: Path) -> list[Path]:
    path = runs_root / "v5_20270101" / "results.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    scaling = _load_json(path)["scaling_curve"]
    ns = [int(n) for n in scaling["meta"]["ns"]]
    speed_exact = []
    speed_bitset = []
    ram_ratio = []
    disk_ratio = []
    for n in ns:
        block = scaling["by_n"][str(n)]
        se = [row["speedup_vs_exact"] for row in block["speedups"]]
        sb = [row["speedup_vs_bitset"] for row in block["speedups"]]
        speed_exact.append(float(np.mean(se)))
        speed_bitset.append(float(np.mean(sb)))
        ram_ratio.append(
            float(block["ram"]["by_method"]["AtlasAdaptiveHNSW+QuantCutover"]["ratio_vs_graph"])
        )
        disk_ratio.append(
            float(
                block["storage"]["by_method"]["AtlasAdaptiveHNSW+QuantCutover"][
                    "ratio_vs_plain_hnsw_raw"
                ]
            )
        )

    fig, axes = plt.subplots(1, 2, figsize=(11.0, 4.4))
    axes[0].plot(ns, speed_exact, marker="o", label="vs ExactSIMD", color="#4C78A8")
    axes[0].plot(ns, speed_bitset, marker="s", label="vs BitsetHNSW", color="#F58518")
    axes[0].axhline(1.0, color="black", linewidth=0.8, linestyle="--")
    axes[0].set_xlabel("N vectors")
    axes[0].set_ylabel("Mean p50 speedup")
    axes[0].set_title("Atlas hybrid speedup, 50K → 200K")
    axes[0].legend(frameon=False)
    axes[0].grid(True, alpha=0.3)
    axes[0].set_xticks(ns)

    axes[1].plot(ns, ram_ratio, marker="o", label="RAM vs graph", color="#E45756")
    axes[1].plot(ns, disk_ratio, marker="s", label="Disk raw vs plain HNSW", color="#54A24B")
    axes[1].set_xlabel("N vectors")
    axes[1].set_ylabel("Overhead ratio")
    axes[1].set_title("RAM / disk overhead shrinks with N")
    axes[1].legend(frameon=False)
    axes[1].grid(True, alpha=0.3)
    axes[1].set_xticks(ns)
    fig.tight_layout()
    return _save(fig, out_dir, "scaling_50k_to_200k")


def _ablation_family_means(ablation: dict[str, Any], family: str, key: str) -> dict[str, float]:
    out: dict[str, list[float]] = {p: [] for p in ablation["policies"]}
    for cell in ablation["cells"].values():
        if cell["family"] != family:
            continue
        for policy, row in cell["policies"].items():
            out[policy].append(float(row[key]))
    return {p: float(np.mean(vals) if vals else 0.0) for p, vals in out.items()}


def plot_trigger_ablation(runs_root: Path, out_dir: Path) -> list[Path]:
    path = runs_root / "v5_20270101" / "results.json"
    if not path.is_file():
        raise FileNotFoundError(path)
    ablation = _load_json(path)["trigger_ablation"]
    policies = list(ablation["policies"])
    trap_recall = _ablation_family_means(ablation, "trap", "recall")
    trap_p50 = _ablation_family_means(ablation, "trap", "p50_ms")
    trap_p99 = _ablation_family_means(ablation, "trap", "p99_ms")
    fa_fire = _ablation_family_means(ablation, "false_alarm", "detector_fire_rate")

    x = np.arange(len(policies))
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 4.2))
    axes[0].bar(x, [trap_recall[p] for p in policies], color="#4C78A8")
    axes[0].set_title("Trap Recall@10")
    axes[0].set_ylim(0.0, 1.05)
    axes[1].bar(x - 0.18, [trap_p50[p] for p in policies], width=0.36, label="p50", color="#F58518")
    axes[1].bar(x + 0.18, [trap_p99[p] for p in policies], width=0.36, label="p99", color="#E45756")
    axes[1].set_title("Trap latency (ms)")
    axes[1].legend(frameon=False)
    axes[2].bar(x, [100.0 * fa_fire[p] for p in policies], color="#54A24B")
    axes[2].set_title("Uncorrelated detector fire (%)")
    axes[2].set_ylim(0.0, 105.0)
    for ax in axes:
        ax.set_xticks(x)
        ax.set_xticklabels(policies, rotation=20, ha="right")
        ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    return _save(fig, out_dir, "trigger_ablation")


def plot_storage(runs_root: Path, out_dir: Path) -> list[Path]:
    v6_path = runs_root / "v6_20270101" / "results.json"
    v5_path = runs_root / "v5_20270101" / "results.json"
    components = None
    ram_methods = None
    title_src = "v5"
    if v6_path.is_file():
        v6 = _load_json(v6_path)
        hard = v6["hard_intrinsic"]
        components = hard["storage"]["components"]
        ram_methods = hard["ram"]["by_method"]
        title_src = "v6 hard_intrinsic"
    elif v5_path.is_file():
        v5 = _load_json(v5_path)
        components = v5["trigger_ablation"]["storage"]["components"]
        ram_methods = None
        title_src = "v5 ablation"
    else:
        raise FileNotFoundError("no v5/v6 storage block found")

    names = [
        "hnsw_graph",
        "fp32_vectors",
        "roaring_predicate_index",
        "quant_1bit_sidecar",
        "anchor_atlas",
    ]
    raw = [components[n]["raw_bytes"] / 1e6 for n in names]
    comp = [components[n]["compressed_bytes"] / 1e6 for n in names]
    x = np.arange(len(names))
    fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.5))
    axes[0].bar(x - 0.18, raw, width=0.36, label="raw", color="#4C78A8")
    axes[0].bar(x + 0.18, comp, width=0.36, label="compressed", color="#F58518")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(names, rotation=25, ha="right")
    axes[0].set_ylabel("On-disk MB")
    axes[0].set_title(f"Serialized component bytes ({title_src})")
    axes[0].legend(frameon=False)
    axes[0].grid(True, axis="y", alpha=0.3)

    if ram_methods:
        methods = list(ram_methods)
        ram_mb = [ram_methods[m]["bytes"] / 1e6 for m in methods]
        axes[1].bar(np.arange(len(methods)), ram_mb, color="#54A24B")
        axes[1].set_xticks(np.arange(len(methods)))
        axes[1].set_xticklabels(methods, rotation=25, ha="right")
        axes[1].set_ylabel("RAM MB")
        axes[1].set_title("Resident RAM by method")
        axes[1].grid(True, axis="y", alpha=0.3)
    else:
        v5 = _load_json(v5_path)
        scale = v5["scaling_curve"]["by_n"]
        ns = sorted(int(k) for k in scale)
        ratios = [
            scale[str(n)]["ram"]["by_method"]["AtlasAdaptiveHNSW+QuantCutover"]["ratio_vs_graph"]
            for n in ns
        ]
        axes[1].plot(ns, ratios, marker="o", color="#E45756")
        axes[1].set_xlabel("N")
        axes[1].set_ylabel("Atlas RAM vs graph")
        axes[1].set_title("v5 scaling RAM ratio")
        axes[1].grid(True, alpha=0.3)
    fig.tight_layout()
    return _save(fig, out_dir, "storage_ram_breakdown")


def generate_all(runs_root: Path | None = None, out_dir: Path | None = None) -> list[Path]:
    runs = Path(runs_root) if runs_root is not None else DEFAULT_RUNS
    out = Path(out_dir) if out_dir is not None else DEFAULT_OUT
    written: list[Path] = []
    written.extend(plot_pareto(runs, out))
    written.extend(plot_scaling(runs, out))
    written.extend(plot_trigger_ablation(runs, out))
    written.extend(plot_storage(runs, out))
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-root", type=Path, default=DEFAULT_RUNS)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    written = generate_all(args.runs_root, args.out_dir)
    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
