"""Markdown report generation for the filtered ANN benchmark."""

from __future__ import annotations

from pathlib import Path
from typing import Any


def _fmt_pct(x: float) -> str:
    return f"{100.0 * x:.2f}%"


def _fmt_ms(x: float) -> str:
    return f"{x:.3f}"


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
    lines.append("All graph methods share the **same HNSW graph and L2 kernel**. "
                 "Ground truth is `ExactSIMD` over the authorized offset set.")
    lines.append("")
    lines.append("## RAM overhead")
    lines.append("")
    lines.append("| Structure | Bytes | Ratio vs plain HNSW graph |")
    lines.append("|---|---:|---:|")
    ram = results["ram"]
    lines.append(f"| Plain HNSW graph | {ram['plain_hnsw_bytes']} | 1.000 |")
    lines.append(
        f"| EpochBridgeHNSW (bitmaps, no bridges) | {ram['epoch_bytes']} | "
        f"{ram['epoch_ratio']:.3f} |"
    )
    lines.append(
        f"| EpochBridgeHNSW+Bridges | {ram['epoch_bridges_bytes']} | "
        f"{ram['epoch_bridges_ratio']:.3f} |"
    )
    lines.append("")
    lines.append("## Revocation leak")
    lines.append("")
    leak = results["revocation"]
    lines.append(
        f"- Queries under churn: **{leak['n_queries']}**  "
        f"- Returned IDs checked: **{leak['n_returned']}**  "
        f"- **Revocation Leak Rate: {_fmt_pct(leak['leak_rate'])}**"
    )
    lines.append("")
    lines.append("## Selectivity × correlation sweep")
    lines.append("")

    methods = results["methods"]
    for regime in results["regimes"]:
        lines.append(f"### Regime: `{regime}`")
        lines.append("")
        header = (
            "| Selectivity | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |"
        )
        lines.append(header)
        lines.append("|---:|---|---:|---:|---:|---:|")
        for sel in results["selectivities"]:
            for method in methods:
                cell = results["cells"][regime][str(sel)][method]
                lines.append(
                    f"| {_fmt_pct(sel)} | `{method}` | {cell['recall']:.3f} | "
                    f"{_fmt_ms(cell['p50_ms'])} | {_fmt_ms(cell['p99_ms'])} | "
                    f"{cell['mean_dist_evals']:.1f} |"
                )
        lines.append("")

    lines.append("## EpochBridge cutover rates")
    lines.append("")
    lines.append(
        "| Regime | Selectivity | Method | Exact floor | Wald-SPRT cutover | Graph completed |"
    )
    lines.append("|---|---:|---|---:|---:|---:|")
    for regime in results["regimes"]:
        for sel in results["selectivities"]:
            for method in ("EpochBridgeHNSW", "EpochBridgeHNSW+Bridges"):
                cell = results["cells"][regime][str(sel)][method]
                cut = cell["cutover"]
                lines.append(
                    f"| `{regime}` | {_fmt_pct(sel)} | `{method}` | "
                    f"{_fmt_pct(cut['exact_floor'])} | {_fmt_pct(cut['sprt_cutover'])} | "
                    f"{_fmt_pct(cut['graph_completed'])} |"
                )
    lines.append("")
    lines.append("## Hierarchical ltree / CoBAC grants")
    lines.append("")
    lines.append("| Workload | Method | Recall@10 | p50 ms | p99 ms | Mean dist evals |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for kind in ("narrow", "union"):
        for method in methods:
            cell = results["hierarchy"][kind][method]
            lines.append(
                f"| `{kind}` | `{method}` | {cell['recall']:.3f} | "
                f"{_fmt_ms(cell['p50_ms'])} | {_fmt_ms(cell['p99_ms'])} | "
                f"{cell['mean_dist_evals']:.1f} |"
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
