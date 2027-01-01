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


def render_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — Benchmark Report")
    lines.append("")
    lines.append(
        f"Measured on **N={meta['n_vectors']}**, **D={meta['dim']}**, "
        f"**Q={meta['n_queries']}** clustered unit-normalized vectors. "
        f"HNSW `M={meta['m']}`, `efConstruction={meta['ef_construction']}`, "
        f"`efSearch={meta['ef_search']}`."
    )
    lines.append("")
    lines.append(
        f"Build time **{meta['build_seconds']:.2f}s**, wall time "
        f"**{meta.get('wall_seconds', 0.0):.2f}s**. Unfiltered Recall@10 = "
        f"**{meta.get('unfiltered_recall', 0.0):.4f}**. Work-budget "
        f"`alpha={meta.get('work_budget_alpha', 1.0)}` (exact SIMD break-even)."
    )
    lines.append("")
    lines.append(
        "All graph methods share the **same HNSW graph and L2 kernel**. "
        "Ground truth is `ExactSIMD` over the predicate match set. "
        "Workloads cover equality, numeric range, and compound predicates. "
        "Cutover % is reported as SPRT / budget for cost-bounded methods."
    )
    lines.append("")
    lines.append("## Pareto summary")
    lines.append("")
    lines.append(
        "| Method | Recall@10 | p50 ms | p99 ms | Mean dist evals | Cutover % (SPRT / budget) | RAM ratio |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for row in results.get("pareto", []):
        if row["method"].startswith("CostBounded"):
            cut = f"{_fmt_pct(row['sprt_cutover'])} / {_fmt_pct(row['budget_cutover'])}"
        else:
            cut = "—"
        lines.append(
            f"| `{row['method']}` | {row['recall']:.3f} | {_fmt_ms(row['p50_ms'])} | "
            f"{_fmt_ms(row['p99_ms'])} | {row['mean_dist_evals']:.1f} | {cut} | "
            f"{row['ram_ratio']:.3f} |"
        )
    lines.append("")
    lines.append("## RAM overhead")
    lines.append("")
    lines.append("| Structure | Bytes | Ratio vs plain HNSW graph |")
    lines.append("|---|---:|---:|")
    ram = results["ram"]
    lines.append(f"| Plain HNSW graph | {ram['plain_hnsw_bytes']} | 1.000 |")
    lines.append(
        f"| CostBoundedAdaptiveHNSW (predicate index, no EMA overlay) | {ram['adaptive_bytes']} | "
        f"{ram['adaptive_ratio']:.3f} |"
    )
    lines.append(
        f"| CostBoundedAdaptiveHNSW+EMA | {ram['ema_bytes']} | "
        f"{ram['ema_ratio']:.3f} |"
    )
    lines.append("")

    methods = results["methods"]
    lines.append("## Selectivity × correlation × predicate type")
    lines.append("")
    for ptype in results["predicate_types"]:
        lines.append(f"## Predicate type: `{ptype}`")
        lines.append("")
        for regime in results["regimes"]:
            lines.append(f"### Regime: `{regime}`")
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

    lines.append("## CostBounded cutover rates")
    lines.append("")
    lines.append(
        "| Predicate | Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Budget cutover | Graph completed |"
    )
    lines.append("|---|---|---:|---|---:|---:|---:|---:|")
    for ptype in results["predicate_types"]:
        for regime in results["regimes"]:
            for sel in results["selectivities"]:
                for method in ("CostBoundedAdaptiveHNSW", "CostBoundedAdaptiveHNSW+EMA"):
                    cell = results["cells"][ptype][regime][str(sel)][method]
                    cut = cell["cutover"]
                    lines.append(
                        f"| `{ptype}` | `{regime}` | {_fmt_pct(sel)} | `{method}` | "
                        f"{_fmt_pct(cut['exact_floor'])} | {_fmt_pct(cut['sprt_cutover'])} | "
                        f"{_fmt_pct(cut['budget_cutover'])} | {_fmt_pct(cut['graph_completed'])} |"
                    )
    lines.append("")
    lines.append("## Key takeaways")
    lines.append("")
    for item in results.get("takeaways", []):
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)


def write_report(results: dict[str, Any], path: str | Path) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_report(results), encoding="utf-8")
    return out
