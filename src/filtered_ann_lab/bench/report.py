"""Markdown report generation for the general predicate-filtered ANN benchmark."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _fmt_pct(x: float) -> str:
    return f"{100.0 * x:.2f}%"


def _fmt_ms(x: float) -> str:
    return f"{x:.3f}"


def _cutover_cell(cell: dict[str, Any]) -> str:
    cut = cell.get("cutover")
    if not cut:
        return "—"
    return f"{_fmt_pct(cut.get('sprt_cutover', 0.0))} / {_fmt_pct(cut.get('budget_cutover', 0.0))}"


def _render_dataset(results: dict[str, Any], heading_prefix: str = "") -> list[str]:
    meta = results["meta"]
    lines: list[str] = []
    dataset = meta.get("dataset", "clustered")
    lines.append(f"{heading_prefix}## Dataset `{dataset}`")
    lines.append("")
    lines.append(
        f"Measured on **N={meta['n_vectors']}**, **D={meta['dim']}**, "
        f"**Q={meta['n_queries']}** `{dataset}` unit-normalized vectors. "
        f"HNSW `M={meta['m']}`, `efConstruction={meta['ef_construction']}`, "
        f"`efSearch={meta['ef_search']}`."
    )
    lines.append("")
    lines.append(
        f"Build time **{meta['build_seconds']:.2f}s**. Unfiltered Recall@10 = "
        f"**{meta.get('unfiltered_recall', 0.0):.4f}**. "
        f"v2 work-budget `alpha={meta.get('work_budget_alpha', 1.0)}`. "
        f"v3 hardware calibration `r_hw={meta.get('r_hw', 0.0):.3f}`, "
        f"`alpha_lat={meta.get('alpha_lat', 0.0):.3f}` "
        f"({meta.get('calibration_seconds', 0.0)*1000:.1f} ms). "
        f"v4 atlas `K={meta.get('atlas_k', 0)}`, IVF `K={meta.get('ivf_k', 0)}`."
    )
    lines.append("")
    lines.append(
        meta.get(
            "timing_boundary",
            "Every method is charged for runtime predicate evaluation plus search.",
        )
    )
    lines.append("")
    lines.append("### Pareto summary")
    lines.append("")
    lines.append(
        "| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio vs graph | RAM ratio vs graph+FP32 | nprobe_eff |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for row in results.get("pareto", []):
        method = row["method"]
        if method.startswith("CostBounded") or method.startswith("AtlasAdaptive"):
            cut = f"{_fmt_pct(row['sprt_cutover'])} / {_fmt_pct(row['budget_cutover'])}"
        elif method in ("BitmapPrunedIVF-RaBitQ", "SOAR-BitmapIVF-RaBitQ"):
            cut = f"— / {_fmt_pct(row['budget_cutover'])}"
        else:
            cut = "—"
        nprobe = (
            f"{row.get('mean_nprobe_eff', 0.0):.2f}"
            if method in ("BitmapPrunedIVF-RaBitQ", "SOAR-BitmapIVF-RaBitQ")
            else "—"
        )
        lines.append(
            f"| `{method}` | {row['recall']:.3f} | {_fmt_ms(row['p50_ms'])} | "
            f"{_fmt_ms(row['p99_ms'])} | {row['mean_dist_evals']:.1f} | {cut} | "
            f"{row['ram_ratio']:.3f} | {row.get('ram_ratio_graph_vectors', row['ram_ratio']):.3f} | "
            f"{nprobe} |"
        )
    lines.append("")
    lines.append("### Cell-by-cell win/loss vs ExactSIMD and BitsetHNSW")
    lines.append("")
    lines.append(
        "| Method | Cells | ≤ ExactSIMD p50 | > ExactSIMD p50 | ≤ BitsetHNSW p50 | > BitsetHNSW p50 | Recall < 0.98 |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for method, viol in results.get("win_loss", {}).items():
        lines.append(
            f"| `{method}` | {viol['cells']} | {viol['faster_or_eq_exact_p50']} | "
            f"{viol['slower_than_exact_p50']} | {viol['faster_or_eq_bitset_p50']} | "
            f"{viol['slower_than_bitset_p50']} | {viol['recall_below_098']} |"
        )
    lines.append("")
    lines.append("### RAM overhead")
    lines.append("")
    lines.append("| Structure | Bytes | Ratio vs plain HNSW graph | Ratio vs graph+FP32 vectors |")
    lines.append("|---|---:|---:|---:|")
    ram = results["ram"]
    graph = max(int(ram["plain_hnsw_bytes"]), 1)
    both = max(int(ram.get("graph_plus_vectors_bytes", graph)), 1)
    lines.append(f"| Plain HNSW graph | {ram['plain_hnsw_bytes']} | 1.000 | {graph / both:.3f} |")
    lines.append(
        f"| FP32 vectors | {ram.get('fp32_vector_bytes', 0)} | "
        f"{int(ram.get('fp32_vector_bytes', 0)) / graph:.3f} | "
        f"{int(ram.get('fp32_vector_bytes', 0)) / both:.3f} |"
    )
    lines.append(
        f"| CostBoundedAdaptiveHNSW (predicate index) | {ram['adaptive_bytes']} | "
        f"{ram['adaptive_ratio']:.3f} | {(ram['adaptive_bytes'] + int(ram.get('fp32_vector_bytes', 0))) / both:.3f} |"
    )
    lines.append(
        f"| CostBoundedAdaptiveHNSW+Teleport | {ram.get('teleport_bytes', ram['adaptive_bytes'])} | "
        f"{ram.get('teleport_ratio', ram['adaptive_ratio']):.3f} | "
        f"{(int(ram.get('teleport_bytes', ram['adaptive_bytes'])) + int(ram.get('fp32_vector_bytes', 0))) / both:.3f} |"
    )
    lines.append(
        f"| QuantCutover sidecar (`{ram.get('sidecar_kind', 'binary')}`) | {ram.get('sidecar_bytes', 0)} | "
        f"{int(ram.get('sidecar_bytes', 0)) / graph:.3f} | {int(ram.get('sidecar_bytes', 0)) / both:.3f} |"
    )
    lines.append(
        f"| CostBoundedAdaptiveHNSW+Teleport+QuantCutover | {ram.get('quant_bytes', 0)} | "
        f"{ram.get('quant_ratio', 1.0):.3f} | {ram.get('quant_ratio_graph_vectors', 1.0):.3f} |"
    )
    lines.append(
        f"| Anchor Atlas (`K={ram.get('atlas_k', 0)}`) | {ram.get('atlas_bytes', 0)} | "
        f"{int(ram.get('atlas_bytes', 0)) / graph:.3f} | {int(ram.get('atlas_bytes', 0)) / both:.3f} |"
    )
    lines.append(
        f"| AtlasAdaptiveHNSW+QuantCutover | {ram.get('atlas_method_bytes', 0)} | "
        f"{ram.get('atlas_ratio', 1.0):.3f} | {ram.get('atlas_ratio_graph_vectors', 1.0):.3f} |"
    )
    lines.append(
        f"| BitmapPrunedIVF-RaBitQ (no HNSW edges; includes FP32) | {ram.get('ivf_bytes', 0)} | "
        f"{ram.get('ivf_ratio', 0.0):.3f} | {ram.get('ivf_ratio_graph_vectors', 0.0):.3f} |"
    )
    lines.append(
        f"| SOAR-BitmapIVF-RaBitQ (no HNSW edges; includes FP32) | {ram.get('soar_bytes', 0)} | "
        f"{ram.get('soar_ratio', 0.0):.3f} | {ram.get('soar_ratio_graph_vectors', 0.0):.3f} |"
    )
    lines.append("")

    methods = results["methods"]
    lines.append("### Selectivity × correlation × predicate type")
    lines.append("")
    for ptype in results["predicate_types"]:
        lines.append(f"#### Predicate type: `{ptype}`")
        lines.append("")
        for regime in results["regimes"]:
            lines.append(f"##### Regime: `{regime}`")
            lines.append("")
            lines.append(
                "| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) |"
            )
            lines.append("|---:|---|---:|---:|---:|---:|---:|")
            for sel in results["selectivities"]:
                for method in methods:
                    cell = results["cells"][ptype][regime][str(sel)][method]
                    lines.append(
                        f"| {_fmt_pct(sel)} | `{method}` | {cell['recall']:.3f} | "
                        f"{_fmt_ms(cell['p50_ms'])} | {_fmt_ms(cell['p99_ms'])} | "
                        f"{cell['mean_dist_evals']:.1f} | {_cutover_cell(cell)} |"
                    )
            lines.append("")

    lines.append("### CostBounded cutover rates")
    lines.append("")
    lines.append(
        "| Predicate | Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Budget cutover | Graph completed |"
    )
    lines.append("|---|---|---:|---|---:|---:|---:|---:|")
    cost_methods = [
        m for m in methods if m.startswith("CostBounded") or m.startswith("AtlasAdaptive")
    ]
    for ptype in results["predicate_types"]:
        for regime in results["regimes"]:
            for sel in results["selectivities"]:
                for method in cost_methods:
                    cell = results["cells"][ptype][regime][str(sel)][method]
                    cut = cell["cutover"]
                    lines.append(
                        f"| `{ptype}` | `{regime}` | {_fmt_pct(sel)} | `{method}` | "
                        f"{_fmt_pct(cut['exact_floor'])} | {_fmt_pct(cut['sprt_cutover'])} | "
                        f"{_fmt_pct(cut['budget_cutover'])} | {_fmt_pct(cut['graph_completed'])} |"
                    )
    lines.append("")
    lines.append("### Key takeaways")
    lines.append("")
    for item in results.get("takeaways", []):
        lines.append(f"- {item}")
    lines.append("")
    return lines


def render_report(results: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — Benchmark Report")
    lines.append("")
    meta = results["meta"]
    lines.append(
        f"v4 suite: **N={meta['n_vectors']}**, **D={meta['dim']}**, **Q={meta['n_queries']}**, "
        f"datasets `{', '.join(meta.get('datasets', ['clustered']))}`. "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**."
    )
    lines.append("")
    lines.append(
        "All graph methods share the **same HNSW graph and L2 kernel**. "
        "Ground truth is `ExactSIMD` over the predicate match set. "
        "Workloads cover equality, numeric range, and compound predicates. "
        "Cutover % is reported as SPRT / budget for cost-bounded methods."
    )
    lines.append("")
    lines.append(
        results.get("meta", {}).get(
            "timing_boundary",
            "Timing includes runtime predicate evaluation for every method.",
        )
    )
    lines.append("")

    datasets = results.get("datasets")
    if datasets:
        for block in datasets.values():
            lines.extend(_render_dataset(block))
    else:
        lines.extend(_render_dataset(results))
    return "\n".join(lines)


def write_report(results: dict[str, Any], path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_report(results), encoding="utf-8")
    return out
