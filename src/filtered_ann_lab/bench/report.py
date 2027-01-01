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


def _fmt_rate(x: float) -> str:
    return f"{100.0 * x:.2f}%"


def render_v5_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    ablation = results["trigger_ablation"]
    scaling = results["scaling_curve"]
    am = ablation["meta"]
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v5 Benchmark Report")
    lines.append("")
    lines.append(
        f"v5 suite: trigger ablation on **N={am['n_vectors']}**, **D={am['dim']}**, "
        f"**Q={am['n_queries']}** `hard_intrinsic`, plus scaling "
        f"**N={' → '.join(str(n) for n in scaling['meta']['ns'])}**, "
        f"**Q={scaling['meta']['n_queries']}**. Wall time **{meta.get('wall_seconds', 0.0):.2f}s**."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    lines.append("## Experiment 1 — Trigger-mechanism ablation")
    lines.append("")
    lines.append(
        f"Shared graph `M={am['m']}`, `efConstruction={am['ef_construction']}`, "
        f"`efSearch={am['ef_search']}`. Build wall **{am.get('build_wall_s', am['build_seconds']):.2f}s**, "
        f"build CPU **{am.get('build_cpu_s', 0.0):.2f}s**. "
        f"Unfiltered Recall@10 = **{am['unfiltered_recall']:.4f}**. "
        f"Atlas `K={am['atlas_k']}` (**{am['atlas_bytes']} bytes**), "
        f"1-bit sidecar **{am['sidecar_bytes']} bytes**. "
        f"Exact-scan floor held at **{am['exact_scan_threshold']}** so 10%–25% cells "
        f"exercise the mid-search trigger rather than the v4 cardinality floor."
    )
    lines.append("")
    lines.append(
        "Policies vary only the mid-search trigger: `WaldSPRT`, `NaiveWindow` "
        "(W=30, pass rate < 5%), `BudgetOnly`, and `UpfrontOnly`."
    )
    lines.append("")
    if ablation.get("trap_checks"):
        lines.append("### Extreme-trap generator checks")
        lines.append("")
        lines.append("| Selectivity | Local k | Mean local match rate | Max local match rate | Mean global selectivity |")
        lines.append("|---:|---:|---:|---:|---:|")
        for sel, check in ablation["trap_checks"].items():
            lines.append(
                f"| {_fmt_pct(float(sel))} | {check['local_k']} | "
                f"{_fmt_rate(check['mean_local_match_rate'])} | "
                f"{_fmt_rate(check['max_local_match_rate'])} | "
                f"{_fmt_rate(check['mean_global_selectivity'])} |"
            )
        lines.append("")
    lines.append("### Ablation cells")
    lines.append("")
    lines.append(
        "| Family | Regime | Selectivity | Policy | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | FP cutover | Detector fire | Time-to-detect hops | Time-to-detect evals | Mid-search cutover |"
    )
    lines.append("|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for cell in ablation["cells"].values():
        for policy, row in cell["policies"].items():
            fp = (
                _fmt_rate(row["false_positive_cutover_rate"])
                if cell["family"] == "false_alarm"
                else "—"
            )
            lines.append(
                f"| `{cell['family']}` | `{cell['regime']}` | {_fmt_pct(cell['selectivity'])} | "
                f"`{policy}` | {row['recall']:.3f} | {_fmt_ms(row['p50_ms'])} | "
                f"{_fmt_ms(row['p99_ms'])} | {_fmt_ms(row.get('cpu_p50_ms', 0.0))} | "
                f"{_fmt_ms(row.get('cpu_p99_ms', 0.0))} | {_fmt_ms(row.get('cpu_mean_ms', 0.0))} | "
                f"{row['mean_dist_evals']:.1f} | {fp} | "
                f"{_fmt_rate(row['detector_fire_rate'])} | "
                f"{row['mean_time_to_detect_hops']:.1f} | {row['mean_time_to_detect_evals']:.1f} | "
                f"{_fmt_rate(row['midsearch_cutover_rate'])} |"
            )
    lines.append("")
    lines.append(
        "False-positive cutover is the share of uncorrelated queries that took a mid-search "
        "cutover (detector or hard budget) when UpfrontOnly HNSW already returned Recall@10 = 1. "
        "Detector fire is reported separately because the shared `alpha_lat` budget can cut over "
        "even when the collapse detector stays quiet. Time-to-detect averages hops and distance "
        "evaluations only over queries where that policy's trigger fired."
    )
    lines.append("")
    lines.append("### Honest verdict")
    lines.append("")
    for item in results.get("verdict", []):
        lines.append(f"- {item}")
    lines.append("")
    lines.append("## Experiment 2 — Scaling curve")
    lines.append("")
    sm = scaling["meta"]
    lines.append(
        f"`hard_intrinsic`, **D={sm['dim']}**, **Q={sm['n_queries']}**, equality predicates, "
        f"regimes `{', '.join(sm['regimes'])}`, selectivities "
        f"{', '.join(_fmt_pct(s) for s in sm['selectivities'])}. {sm.get('note', '')}"
    )
    lines.append("")
    lines.append("### Build parameters and unfiltered HNSW Recall@10")
    lines.append("")
    lines.append(
        "| N | M | efConstruction | efSearch | Build wall s | Build CPU s | Unfiltered Recall@10 | Atlas K |"
    )
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for n_key, block in scaling["by_n"].items():
        bm = block["meta"]
        lines.append(
            f"| {bm['n_vectors']} | {bm['m']} | {bm['ef_construction']} | {bm['ef_search']} | "
            f"{bm.get('build_wall_s', bm['build_seconds']):.2f} | {bm.get('build_cpu_s', 0.0):.2f} | "
            f"{bm['unfiltered_recall']:.4f} | {bm['atlas_k']} |"
        )
    lines.append("")
    for n_key, block in scaling["by_n"].items():
        bm = block["meta"]
        ram = block["ram"]
        lines.append(f"### N={bm['n_vectors']}")
        lines.append("")
        lines.append(
            "| Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM vs graph | RAM vs graph+FP32 |"
        )
        lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for regime in sm["regimes"]:
            for sel in sm["selectivities"]:
                for method in sm["methods"]:
                    cell = block["cells"][regime][str(sel)][method]
                    info = ram["by_method"][method]
                    lines.append(
                        f"| `{regime}` | {_fmt_pct(sel)} | `{method}` | {cell['recall']:.3f} | "
                        f"{_fmt_ms(cell['p50_ms'])} | {_fmt_ms(cell['p99_ms'])} | "
                        f"{_fmt_ms(cell.get('cpu_p50_ms', 0.0))} | {_fmt_ms(cell.get('cpu_p99_ms', 0.0))} | "
                        f"{_fmt_ms(cell.get('cpu_mean_ms', 0.0))} | "
                        f"{cell['mean_dist_evals']:.1f} | {info['bytes']} | "
                        f"{info['ratio_vs_graph']:.3f} | {info['ratio_vs_graph_fp32']:.3f} |"
                    )
        lines.append("")
        lines.append("| Regime | Selectivity | Atlas p50 ms | ExactSIMD p50 ms | BitsetHNSW p50 ms | Speedup vs ExactSIMD | Speedup vs BitsetHNSW |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        for row in block["speedups"]:
            lines.append(
                f"| `{row['regime']}` | {_fmt_pct(row['selectivity'])} | "
                f"{_fmt_ms(row['atlas_p50_ms'])} | {_fmt_ms(row['exact_p50_ms'])} | "
                f"{_fmt_ms(row['bitset_p50_ms'])} | {row['speedup_vs_exact']:.2f}× | "
                f"{row['speedup_vs_bitset']:.2f}× |"
            )
        lines.append("")
        lines.append(
            f"Atlas RAM at N={bm['n_vectors']}: atlas **{ram['atlas_bytes']} bytes**, "
            f"sidecar **{ram['sidecar_bytes']} bytes**, method **{ram['atlas_method_bytes']} bytes** "
            f"plus FP32 vectors."
        )
        lines.append("")
    lines.append("### Speedup versus N")
    lines.append("")
    lines.append("| N | Mean Atlas speedup vs ExactSIMD | Mean Atlas speedup vs BitsetHNSW |")
    lines.append("|---:|---:|---:|")
    for n_key, block in scaling["by_n"].items():
        vs_e = [row["speedup_vs_exact"] for row in block["speedups"]]
        vs_b = [row["speedup_vs_bitset"] for row in block["speedups"]]
        mean_e = sum(vs_e) / len(vs_e) if vs_e else 0.0
        mean_b = sum(vs_b) / len(vs_b) if vs_b else 0.0
        lines.append(f"| {n_key} | {mean_e:.2f}× | {mean_b:.2f}× |")
    lines.append("")
    lines.extend(_render_storage_cpu_section(results))
    return "\n".join(lines)


def _render_storage_cpu_section(results: dict[str, Any]) -> list[str]:
    ablation = results["trigger_ablation"]
    scaling = results["scaling_curve"]
    lines: list[str] = []
    lines.append("## Storage & CPU Footprint")
    lines.append("")
    lines.append(
        "Per-query CPU time uses `time.process_time()` (process user+sys CPU) alongside "
        "wall-clock latency, so multi-threaded ExactSIMD BLAS and single-threaded graph "
        "walks are compared on actual CPU work. On-disk sizes are serialized component "
        "bytes: `np.savez` / raw roaring blobs for uncompressed, and `np.savez_compressed` "
        "/ zlib for compressed. Ratios are versus plain HNSW (`hnsw_graph + fp32_vectors`) "
        "and versus raw `fp32_vectors` alone. `ivf_lists` is unused in the v5 suite."
    )
    lines.append("")
    am = ablation["meta"]
    lines.append(
        f"Ablation HNSW build: wall **{am.get('build_wall_s', am['build_seconds']):.2f}s**, "
        f"CPU **{am.get('build_cpu_s', 0.0):.2f}s**. "
        f"Atlas build CPU **{am.get('atlas_build_cpu_s', 0.0):.2f}s**; "
        f"sidecar build CPU **{am.get('sidecar_build_cpu_s', 0.0):.2f}s**."
    )
    lines.append("")
    lines.append("### Ablation on-disk components")
    lines.append("")
    lines.extend(_storage_component_table(ablation.get("storage", {})))
    lines.append("### Ablation per-method disk footprint")
    lines.append("")
    lines.extend(_storage_method_table(ablation.get("storage", {}), ablation.get("policies", [])))
    lines.append("### Ablation mean CPU vs wall")
    lines.append("")
    lines.append("| Policy | Mean wall p50 ms | Mean CPU p50 ms | Mean CPU mean ms |")
    lines.append("|---|---:|---:|---:|")
    for policy in ablation.get("policies", []):
        walls = []
        cpu50 = []
        cpu_mean = []
        for cell in ablation["cells"].values():
            row = cell["policies"][policy]
            walls.append(row["p50_ms"])
            cpu50.append(row.get("cpu_p50_ms", 0.0))
            cpu_mean.append(row.get("cpu_mean_ms", 0.0))
        n = max(len(walls), 1)
        lines.append(
            f"| `{policy}` | {sum(walls)/n:.3f} | {sum(cpu50)/n:.3f} | {sum(cpu_mean)/n:.3f} |"
        )
    lines.append("")
    for n_key, block in scaling["by_n"].items():
        bm = block["meta"]
        lines.append(f"### Scaling N={bm['n_vectors']} storage and build CPU")
        lines.append("")
        lines.append(
            f"Build wall **{bm.get('build_wall_s', bm['build_seconds']):.2f}s**, "
            f"build CPU **{bm.get('build_cpu_s', 0.0):.2f}s**."
        )
        lines.append("")
        lines.extend(_storage_component_table(block.get("storage", {})))
        lines.extend(
            _storage_method_table(block.get("storage", {}), scaling["meta"]["methods"])
        )
        lines.append("| Method | Mean wall p50 ms | Mean CPU p50 ms | Mean CPU mean ms |")
        lines.append("|---|---:|---:|---:|")
        for method in scaling["meta"]["methods"]:
            walls = []
            cpu50 = []
            cpu_mean = []
            for regime in scaling["meta"]["regimes"]:
                for sel in scaling["meta"]["selectivities"]:
                    cell = block["cells"][regime][str(sel)][method]
                    walls.append(cell["p50_ms"])
                    cpu50.append(cell.get("cpu_p50_ms", 0.0))
                    cpu_mean.append(cell.get("cpu_mean_ms", 0.0))
            n = max(len(walls), 1)
            lines.append(
                f"| `{method}` | {sum(walls)/n:.3f} | {sum(cpu50)/n:.3f} | {sum(cpu_mean)/n:.3f} |"
            )
        lines.append("")
    return lines


def _storage_component_table(storage: dict[str, Any]) -> list[str]:
    lines = [
        "| Component | Raw bytes | Compressed bytes |",
        "|---|---:|---:|",
    ]
    for name, info in storage.get("components", {}).items():
        lines.append(
            f"| `{name}` | {info.get('raw_bytes', 0)} | {info.get('compressed_bytes', 0)} |"
        )
    lines.append("")
    return lines


def _storage_method_table(storage: dict[str, Any], methods: list[str] | tuple[str, ...]) -> list[str]:
    lines = [
        "| Method | Raw bytes | Compressed bytes | Raw vs plain HNSW | Compressed vs plain HNSW | Raw vs FP32 | Compressed vs FP32 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    by_method = storage.get("by_method", {})
    for method in methods:
        info = by_method.get(method, {})
        lines.append(
            f"| `{method}` | {info.get('raw_bytes', 0)} | {info.get('compressed_bytes', 0)} | "
            f"{info.get('ratio_vs_plain_hnsw_raw', 0.0):.3f} | "
            f"{info.get('ratio_vs_plain_hnsw_compressed', 0.0):.3f} | "
            f"{info.get('ratio_vs_fp32_raw', 0.0):.3f} | "
            f"{info.get('ratio_vs_fp32_compressed', 0.0):.3f} |"
        )
    lines.append("")
    return lines


TIMING_FALLBACK = "Timing includes runtime predicate evaluation for every method."


def _render_v6_dataset(block: dict[str, Any]) -> list[str]:
    meta = block["meta"]
    lines: list[str] = []
    dataset = meta.get("dataset", "hard_intrinsic")
    lines.append(f"## Dataset `{dataset}`")
    lines.append("")
    source = meta.get("source") or {}
    if source.get("source_url"):
        lines.append(
            f"Public source **{source.get('dataset_name', dataset)}** from "
            f"`{source['source_url']}` (SHA-256 `{source.get('sha256', '')}`). "
            f"Deterministic subset **N={meta['n_vectors']}**, **D={meta['dim']}**, "
            f"**Q={meta['n_queries']}**, unit-normalized."
        )
        lines.append("")
    lines.append(
        f"Measured on **N={meta['n_vectors']}**, **D={meta['dim']}**, "
        f"**Q={meta['n_queries']}** `{dataset}` vectors. "
        f"HNSW `M={meta['m']}`, `efConstruction={meta['ef_construction']}`, "
        f"`efSearch={meta['ef_search']}`."
    )
    lines.append("")
    lines.append(
        f"Build wall **{meta.get('build_wall_s', meta['build_seconds']):.2f}s**, "
        f"build CPU **{meta.get('build_cpu_s', 0.0):.2f}s**. "
        f"Unfiltered Recall@10 = **{meta.get('unfiltered_recall', 0.0):.4f}**. "
        f"Exact-scan floor **{meta.get('exact_scan_threshold', 0)}**. "
        f"Hardware calibration `r_hw={meta.get('r_hw', 0.0):.3f}`, "
        f"`alpha_lat={meta.get('alpha_lat', 0.0):.3f}`. "
        f"Atlas `K={meta.get('atlas_k', 0)}`."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    lines.append("### Pareto summary")
    lines.append("")
    lines.append(
        "| Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for row in block.get("pareto", []):
        lines.append(
            f"| `{row['method']}` | {row['recall']:.3f} | {_fmt_ms(row['p50_ms'])} | "
            f"{_fmt_ms(row['p99_ms'])} | {_fmt_ms(row.get('cpu_p50_ms', 0.0))} | "
            f"{_fmt_ms(row.get('cpu_p99_ms', 0.0))} | {_fmt_ms(row.get('cpu_mean_ms', 0.0))} | "
            f"{row['mean_dist_evals']:.1f} | {row.get('ram_bytes', 0)} | "
            f"{row.get('ram_ratio', 0.0):.3f} |"
        )
    lines.append("")
    ram = block.get("ram", {})
    lines.append(
        f"Plain HNSW graph **{ram.get('plain_hnsw_bytes', 0)} bytes**, "
        f"FP32 vectors **{ram.get('fp32_vector_bytes', 0)} bytes**, "
        f"1-bit sidecar **{ram.get('sidecar_bytes', 0)} bytes**, "
        f"Anchor Atlas **{ram.get('atlas_bytes', 0)} bytes**."
    )
    lines.append("")
    lines.append("### Cell-by-cell results")
    lines.append("")
    lines.append(
        "| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |"
    )
    lines.append("|---|---|---:|---|---:|---:|---:|---:|---:|---:|")
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                cell_block = block["cells"][ptype][regime][str(sel)]
                for method in block["methods"]:
                    cell = cell_block[method]
                    lines.append(
                        f"| `{ptype}` | `{regime}` | {_fmt_pct(sel)} | `{method}` | "
                        f"{cell['recall']:.3f} | {_fmt_ms(cell['p50_ms'])} | "
                        f"{_fmt_ms(cell['p99_ms'])} | {_fmt_ms(cell.get('cpu_p50_ms', 0.0))} | "
                        f"{_fmt_ms(cell.get('cpu_p99_ms', 0.0))} | {cell['mean_dist_evals']:.1f} |"
                    )
    lines.append("")
    if block.get("win_loss"):
        lines.append("### Win/loss vs ExactSIMD and BitsetHNSW")
        lines.append("")
        for method, wl in block["win_loss"].items():
            lines.append(
                f"- `{method}`: ≤ ExactSIMD p50 in {wl['faster_or_eq_exact_p50']}/{wl['cells']} cells; "
                f"≤ BitsetHNSW p50 in {wl['faster_or_eq_bitset_p50']}/{wl['cells']} cells; "
                f"{wl['recall_below_098']}/{wl['cells']} cells below 0.98 recall; "
                f"adversarial 10%–25% slower than ExactSIMD p50 in "
                f"{wl['adversarial_10_25_slower_than_exact_p50']}/{wl['adversarial_10_25_cells']} cells."
            )
        lines.append("")
    storage = block.get("storage")
    if storage:
        lines.append("### Storage footprint")
        lines.append("")
        lines.append("| Component | Raw bytes | Compressed bytes |")
        lines.append("|---|---:|---:|")
        for name, info in storage.get("components", {}).items():
            lines.append(
                f"| `{name}` | {info.get('raw_bytes', 0)} | {info.get('compressed_bytes', 0)} |"
            )
        lines.append("")
        lines.extend(_storage_method_table(storage, block["methods"]))
    return lines


def render_v6_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v6 Benchmark Report")
    lines.append("")
    lines.append(
        f"v6 Occam suite: **N={meta['n_vectors']}**, **Q={meta['n_queries']}**, "
        f"methods `{', '.join(meta.get('methods', []))}`. "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    real = meta.get("real_embedding") or {}
    if real.get("ok"):
        lines.append(
            f"Real embedding dataset `{real.get('dataset_name')}` from `{real.get('source_url')}` "
            f"SHA-256 `{real.get('sha256')}`, file **{real.get('file_bytes', 0)} bytes**, "
            f"source train **{real.get('source_train_count')}** × **{real.get('source_dim')}d**."
        )
    elif real.get("attempted"):
        lines.append(
            f"Real embedding download failed: `{real.get('error', 'unknown error')}`."
        )
    lines.append("")
    datasets = results.get("datasets") or {}
    for block in datasets.values():
        lines.extend(_render_v6_dataset(block))
    if results.get("verdict"):
        lines.append("## Occam verdict")
        lines.append("")
        for item in results["verdict"]:
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines)


def _render_v7_dataset(block: dict[str, Any]) -> list[str]:
    meta = block["meta"]
    lines: list[str] = []
    dataset = meta.get("dataset", "hard_intrinsic")
    lines.append(f"## Dataset `{dataset}`")
    lines.append("")
    source = meta.get("source") or {}
    if source.get("source_url"):
        lines.append(
            f"Public source **{source.get('dataset_name', dataset)}** from "
            f"`{source['source_url']}` (SHA-256 `{source.get('sha256', '')}`). "
            f"Deterministic subset **N={meta['n_vectors']}**, **D={meta['dim']}**, "
            f"**Q={meta['n_queries']}**, unit-normalized."
        )
        lines.append("")
    lines.append(
        f"Measured on **N={meta['n_vectors']}**, **D={meta['dim']}**, "
        f"**Q={meta['n_queries']}** `{dataset}` vectors. "
        f"HNSW `M={meta['m']}`, `efConstruction={meta['ef_construction']}`, "
        f"`efSearch={meta['ef_search']}`."
    )
    lines.append("")
    lines.append(
        f"Build wall **{meta.get('build_wall_s', meta['build_seconds']):.2f}s**, "
        f"build CPU **{meta.get('build_cpu_s', 0.0):.2f}s**. "
        f"Sidecar build wall/CPU **{meta.get('sidecar_build_seconds', 0.0):.2f}s / "
        f"{meta.get('sidecar_build_cpu_s', 0.0):.2f}s**. "
        f"Unfiltered Recall@10 = **{meta.get('unfiltered_recall', 0.0):.4f}**. "
        f"Exact-scan floor **{meta.get('exact_scan_threshold', 0)}**. "
        f"BudgetQuant `r_hw={meta.get('r_hw', 0.0):.3f}`, `alpha_lat={meta.get('alpha_lat', 0.0):.3f}`."
        + (
            ""
            if meta.get("compiled")
            else (
                f" QuantGraph `r_hw={meta.get('quant_graph_r_hw', 0.0):.3f}`, "
                f"`alpha_lat={meta.get('quant_graph_alpha_lat', 0.0):.3f}`, "
                f"FP32 floor={meta.get('quant_graph_use_fp32_floor', True)}."
            )
        )
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    lines.append("### Pareto summary")
    lines.append("")
    lines.append(
        "| Method | Recall@10 | min Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals | RAM bytes | RAM ratio vs graph |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for row in block.get("pareto", []):
        lines.append(
            f"| `{row['method']}` | {row['recall']:.3f} | {row.get('min_recall', row['recall']):.3f} | "
            f"{_fmt_ms(row['p50_ms'])} | {_fmt_ms(row['p99_ms'])} | "
            f"{_fmt_ms(row.get('cpu_p50_ms', 0.0))} | {_fmt_ms(row.get('cpu_p99_ms', 0.0))} | "
            f"{_fmt_ms(row.get('cpu_mean_ms', 0.0))} | {row['mean_dist_evals']:.1f} | "
            f"{row.get('ram_bytes', 0)} | {row.get('ram_ratio', 0.0):.3f} |"
        )
    lines.append("")
    ram = block.get("ram", {})
    lines.append(
        f"Plain HNSW graph **{ram.get('plain_hnsw_bytes', 0)} bytes**, "
        f"FP32 vectors **{ram.get('fp32_vector_bytes', 0)} bytes**, "
        f"1-bit sidecar **{ram.get('sidecar_bytes', 0)} bytes**, "
        + (
            f"SQ4 sidecar **{ram.get('sq4_bytes', 0)} bytes**, "
            if ram.get("sq4_bytes")
            else ""
        )
        + f"predicate index **{ram.get('predicate_index_bytes', 0)} bytes**."
    )
    lines.append("")
    lines.append("### Cell-by-cell results")
    lines.append("")
    lines.append(
        "| Predicate | Regime | Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | Mean dist evals |"
    )
    lines.append("|---|---|---:|---|---:|---:|---:|---:|---:|---:|")
    for ptype in block["predicate_types"]:
        for regime in block["regimes"]:
            for sel in block["selectivities"]:
                cell_block = block["cells"][ptype][regime][str(sel)]
                for method in block["methods"]:
                    cell = cell_block[method]
                    lines.append(
                        f"| `{ptype}` | `{regime}` | {_fmt_pct(sel)} | `{method}` | "
                        f"{cell['recall']:.3f} | {_fmt_ms(cell['p50_ms'])} | "
                        f"{_fmt_ms(cell['p99_ms'])} | {_fmt_ms(cell.get('cpu_p50_ms', 0.0))} | "
                        f"{_fmt_ms(cell.get('cpu_p99_ms', 0.0))} | {cell['mean_dist_evals']:.1f} |"
                    )
    lines.append("")
    if block.get("win_loss"):
        lines.append("### Win/loss vs ExactSIMD and UpfrontQuantExactSIMD")
        lines.append("")
        for method, wl in block["win_loss"].items():
            lines.append(
                f"- `{method}`: ≤ ExactSIMD p50 in {wl['faster_or_eq_exact_p50']}/{wl['cells']} cells; "
                f"≤ UpfrontQuantExactSIMD p50 in {wl.get('faster_or_eq_upfront_p50', 0)}/{wl['cells']} cells; "
                f"{wl['recall_below_098']}/{wl['cells']} cells below 0.98 recall "
                f"(worst {wl.get('worst_recall', 0.0):.3f})."
            )
        lines.append("")
    storage = block.get("storage")
    if storage:
        lines.append("### Storage footprint")
        lines.append("")
        lines.append("| Component | Raw bytes | Compressed bytes |")
        lines.append("|---|---:|---:|")
        for name, info in storage.get("components", {}).items():
            lines.append(
                f"| `{name}` | {info.get('raw_bytes', 0)} | {info.get('compressed_bytes', 0)} |"
            )
        lines.append("")
        lines.extend(_storage_method_table(storage, block["methods"]))
    return lines


def _render_v7_scale_block(n_key: str, block: dict[str, Any]) -> list[str]:
    lines = [f"## Scaling `hard_intrinsic` N={n_key}", ""]
    lines.extend(_render_v7_dataset(block))
    sweep = block.get("rerank_sweep") or {}
    if sweep:
        lines.append("### UpfrontQuantExactSIMD rerank sweep (equality / uncorrelated)")
        lines.append("")
        lines.append(
            "| Selectivity | rerank_k | Recall@10 | p50 ms | p99 ms | CPU p50 ms |"
        )
        lines.append("|---:|---:|---:|---:|---:|---:|")
        for sel, by_rk in sweep.items():
            for rk, cell in by_rk.items():
                lines.append(
                    f"| {_fmt_pct(float(sel))} | {rk} | {cell['recall']:.3f} | "
                    f"{_fmt_ms(cell['p50_ms'])} | {_fmt_ms(cell['p99_ms'])} | "
                    f"{_fmt_ms(cell.get('cpu_p50_ms', 0.0))} |"
                )
        lines.append("")
        lines.append(
            "Primary apples-to-apples comparison stays at top-`4k`. "
            "`8k`/`16k` rows are a diagnostic of 1-bit ranking quality."
        )
        lines.append("")
    return lines


def _render_v7_probe(probe: dict[str, Any]) -> list[str]:
    meta = probe["meta"]
    lines = [
        "## 1M `UpfrontQuantExactSIMD` latency probe",
        "",
        f"N=**{meta['n_vectors']}**, D=**{meta['dim']}**, Q=**{meta['n_queries']}**, "
        f"`hard_intrinsic`, `{meta['predicate_type']}` / `{meta['regime']}`. "
        f"HNSW graph built: **{meta.get('hnsw_built', False)}**. "
        f"Sidecar build wall/CPU **{meta.get('sidecar_build_seconds', 0.0):.2f}s / "
        f"{meta.get('sidecar_build_cpu_s', 0.0):.2f}s**.",
        "",
        meta.get("timing_boundary", TIMING_FALLBACK),
        "",
        "| Selectivity | Method | Recall@10 | p50 ms | p99 ms | CPU p50 ms | CPU p99 ms | CPU mean ms | Mean dist evals |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for sel, cell in probe.get("cells", {}).items():
        for method in probe.get("methods", []):
            row = cell[method]
            lines.append(
                f"| {_fmt_pct(float(sel))} | `{method}` | {row['recall']:.3f} | "
                f"{_fmt_ms(row['p50_ms'])} | {_fmt_ms(row['p99_ms'])} | "
                f"{_fmt_ms(row.get('cpu_p50_ms', 0.0))} | {_fmt_ms(row.get('cpu_p99_ms', 0.0))} | "
                f"{_fmt_ms(row.get('cpu_mean_ms', 0.0))} | {row['mean_dist_evals']:.1f} |"
            )
        sweep = cell.get("rerank_sweep") or {}
        for rk, srow in sweep.items():
            lines.append(
                f"| {_fmt_pct(float(sel))} | `UpfrontQuantExactSIMD@{rk}` | {srow['recall']:.3f} | "
                f"{_fmt_ms(srow['p50_ms'])} | {_fmt_ms(srow['p99_ms'])} | "
                f"{_fmt_ms(srow.get('cpu_p50_ms', 0.0))} | {_fmt_ms(srow.get('cpu_p99_ms', 0.0))} | "
                f"{_fmt_ms(srow.get('cpu_mean_ms', 0.0))} | {srow['mean_dist_evals']:.1f} |"
            )
    lines.append("")
    ram = probe.get("ram", {})
    lines.append(
        f"RAM: FP32 vectors **{ram.get('fp32_vector_bytes', 0)} bytes**, "
        f"1-bit sidecar **{ram.get('sidecar_bytes', 0)} bytes**, "
        f"predicate index **{ram.get('predicate_index_bytes', 0)} bytes**, "
        f"UpfrontQuant total **{ram.get('upfront_bytes', 0)} bytes**."
    )
    lines.append("")
    storage = probe.get("storage")
    if storage:
        lines.append("### 1M storage footprint")
        lines.append("")
        lines.extend(_storage_component_table(storage))
        lines.extend(_storage_method_table(storage, probe.get("methods", [])))
    return lines


def render_v7_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v7 Benchmark Report")
    lines.append("")
    lines.append(
        f"v7 killer-baseline suite: methods `{', '.join(meta.get('methods', []))}`. "
        f"Scale N=`{', '.join(str(n) for n in meta.get('scale_ns', []))}`. "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    real = meta.get("real_embedding") or {}
    if real.get("ok"):
        lines.append(
            f"Real embedding dataset `{real.get('dataset_name')}` from `{real.get('source_url')}` "
            f"SHA-256 `{real.get('sha256')}`, file **{real.get('file_bytes', 0)} bytes**, "
            f"source train **{real.get('source_train_count')}** × **{real.get('source_dim')}d**."
        )
        lines.append("")
    elif real.get("attempted"):
        lines.append(
            f"Real embedding download failed: `{real.get('error', 'unknown error')}`."
        )
        lines.append("")
    scaling = results.get("scaling_curve") or {}
    for n_key, block in (scaling.get("by_n") or {}).items():
        lines.extend(_render_v7_scale_block(n_key, block))
    real_block = results.get("real_public")
    if real_block is not None:
        lines.append("## Public `glove-100-angular`")
        lines.append("")
        lines.extend(_render_v7_dataset(real_block))
        sweep = real_block.get("rerank_sweep") or {}
        if sweep:
            lines.append("### GloVe UpfrontQuantExactSIMD rerank sweep")
            lines.append("")
            lines.append("| Selectivity | rerank_k | Recall@10 | p50 ms | p99 ms |")
            lines.append("|---:|---:|---:|---:|---:|")
            for sel, by_rk in sweep.items():
                for rk, cell in by_rk.items():
                    lines.append(
                        f"| {_fmt_pct(float(sel))} | {rk} | {cell['recall']:.3f} | "
                        f"{_fmt_ms(cell['p50_ms'])} | {_fmt_ms(cell['p99_ms'])} |"
                    )
            lines.append("")
    probe = results.get("million_probe")
    if probe is not None:
        lines.extend(_render_v7_probe(probe))
    crossover = results.get("crossover") or {}
    if crossover:
        lines.append("## Scale crossover vs `UpfrontQuantExactSIMD`")
        lines.append("")
        lines.append(
            f"BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
            f"**{crossover.get('budget_win_cells', 0)}/{crossover.get('n_cells', 0)}** cells. "
            f"QuantGraphBudgetHNSW beat UpfrontQuantExactSIMD p50 in "
            f"**{crossover.get('quant_graph_win_cells', 0)}/{crossover.get('n_cells', 0)}** cells."
        )
        lines.append("")
        first_b = crossover.get("first_budget_win")
        first_q = crossover.get("first_quant_graph_win")
        if first_b:
            lines.append(
                f"First BudgetQuantHNSW win: N={first_b['n_vectors']} "
                f"{first_b['predicate_type']}/{first_b['regime']}/s={first_b['selectivity']} "
                f"(Budget {first_b['budget_p50_ms']:.3f} ms vs Upfront {first_b['upfront_p50_ms']:.3f} ms)."
            )
        else:
            lines.append("BudgetQuantHNSW never beat UpfrontQuantExactSIMD p50 on the 50K–200K grid.")
        if first_q:
            lines.append(
                f"First QuantGraphBudgetHNSW win: N={first_q['n_vectors']} "
                f"{first_q['predicate_type']}/{first_q['regime']}/s={first_q['selectivity']} "
                f"(QuantGraph {first_q['quant_graph_p50_ms']:.3f} ms vs Upfront {first_q['upfront_p50_ms']:.3f} ms)."
            )
        else:
            lines.append(
                "QuantGraphBudgetHNSW never beat UpfrontQuantExactSIMD p50 on the 50K–200K grid."
            )
        lines.append("")
    if results.get("verdict"):
        lines.append("## Honest verdict")
        lines.append("")
        for item in results["verdict"]:
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines)


def _render_v8_million(block: dict[str, Any]) -> list[str]:
    meta = block["meta"]
    lines = [
        "## Real 1M compiled crossover",
        "",
        f"N=**{meta['n_vectors']}**, D=**{meta['dim']}**, Q=**{meta['n_queries']}**, "
        f"`hard_intrinsic`, equality predicates. HNSW graph built: **{meta.get('hnsw_built', True)}**. "
        f"`M={meta['m']}`, `efConstruction={meta['ef_construction']}`, `efSearch={meta['ef_search']}`. "
        f"Build wall/CPU **{meta.get('build_wall_s', 0.0):.2f}s / {meta.get('build_cpu_s', 0.0):.2f}s**. "
        f"Unfiltered Recall@10 = **{meta.get('unfiltered_recall', 0.0):.4f}**.",
        "",
        meta.get("timing_boundary", TIMING_FALLBACK),
        "",
    ]
    lines.extend(_render_v7_dataset(block)[1:])
    return lines


def render_v9_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    isa = meta.get("isa") or {}
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v9 Benchmark Report")
    lines.append("")
    lines.append(
        f"v9 compiled C99 suite: methods `{', '.join(meta.get('methods', []))}`. "
        f"Scale N=`{', '.join(str(n) for n in meta.get('scale_ns', []))}`. "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**. "
        f"C99 flags `{meta.get('c99_compile_flags', '')}`."
    )
    lines.append("")
    simd = meta.get("cpu_simd") or {}
    lines.append(
        f"CPU `{meta.get('cpu_model', 'unknown')}`. Host SIMD flags: "
        f"AVX2=**{simd.get('avx2', False)}**, AVX-512=**{simd.get('avx512', simd.get('avx512f', False))}**, "
        f"FMA=**{simd.get('fma', False)}**, POPCNT=**{simd.get('popcnt', False)}**."
    )
    lines.append("")
    lines.append(
        f"ISA runtime: flags `{isa.get('isa_flags', '')}` "
        f"({', '.join(isa.get('isa_flag_names') or []) or 'none'}); "
        f"FastScan AVX2 vpshufb path **{isa.get('fastscan_uses_avx2', False)}**."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    real = meta.get("real_embedding") or {}
    if real.get("ok"):
        lines.append(
            f"Real embedding dataset `{real.get('dataset_name')}` from `{real.get('source_url')}` "
            f"SHA-256 `{real.get('sha256')}`, file **{real.get('file_bytes', 0)} bytes**, "
            f"source train **{real.get('source_train_count')}** × **{real.get('source_dim')}d**."
        )
        lines.append("")
    elif real.get("attempted"):
        lines.append(
            f"Real embedding download failed: `{real.get('error', 'unknown error')}`."
        )
        lines.append("")
    scaling = results.get("scaling_curve") or {}
    for n_key, block in (scaling.get("by_n") or {}).items():
        bmeta = block.get("meta", {})
        lines.append(f"## Scaling `hard_intrinsic` N={n_key}")
        lines.append("")
        lines.append(
            f"Sidecar build wall/CPU **{bmeta.get('sidecar_build_seconds', 0.0):.2f}s / "
            f"{bmeta.get('sidecar_build_cpu_s', 0.0):.2f}s**."
        )
        lines.append("")
        lines.extend(_render_v7_dataset(block))
    real_block = results.get("real_public")
    if real_block is not None:
        lines.append("## Public `glove-100-angular`")
        lines.append("")
        lines.extend(_render_v7_dataset(real_block))
    million = results.get("million_crossover")
    if million is not None:
        lines.extend(_render_v8_million(million))
    crossover = results.get("crossover") or {}
    if crossover:
        lines.append("## FastScan vs compiled scans and BudgetQuantHNSW")
        lines.append("")
        lines.append(
            f"UpfrontSQ4FastScan beat ExactSIMD p50 in "
            f"**{crossover.get('fastscan_win_vs_exact', 0)}/{crossover.get('n_cells', 0)}** cells, "
            f"beat UpfrontQuantExactSIMD in "
            f"**{crossover.get('fastscan_win_vs_upfront', 0)}/{crossover.get('n_cells', 0)}** cells, "
            f"and beat scalar UpfrontSQ4ExactSIMD in "
            f"**{crossover.get('fastscan_win_vs_sq4', 0)}/{crossover.get('n_cells', 0)}** cells."
        )
        lines.append("")
        lines.append(
            f"Above the exact-scan floor, BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
            f"**{crossover.get('budget_win_vs_upfront_above_floor', 0)}/"
            f"{crossover.get('above_floor_cells', 0)}** cells and beat UpfrontSQ4FastScan p50 in "
            f"**{crossover.get('budget_win_vs_fastscan_above_floor', 0)}/"
            f"{crossover.get('above_floor_cells', 0)}** cells."
        )
        lines.append("")
        if million is not None:
            lines.append(
                f"At 1M, UpfrontSQ4FastScan beat ExactSIMD p50 in "
                f"**{crossover.get('million_fastscan_beats_exact', 0)}/"
                f"{crossover.get('million_cells', 0)}** cells, "
                f"beat UpfrontQuantExactSIMD in "
                f"**{crossover.get('million_fastscan_beats_upfront', 0)}/"
                f"{crossover.get('million_cells', 0)}** cells, and "
                f"BudgetQuantHNSW beat UpfrontSQ4FastScan in "
                f"**{crossover.get('million_budget_beats_fastscan', 0)}/"
                f"{crossover.get('million_cells', 0)}** cells."
            )
            lines.append("")
    if results.get("verdict"):
        lines.append("## Honest verdict")
        lines.append("")
        for item in results["verdict"]:
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines)


def render_v8_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v8 Benchmark Report")
    lines.append("")
    lines.append(
        f"v8 compiled C99 suite: methods `{', '.join(meta.get('methods', []))}`. "
        f"Scale N=`{', '.join(str(n) for n in meta.get('scale_ns', []))}`. "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**. "
        f"C99 flags `{meta.get('c99_compile_flags', '')}`."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    real = meta.get("real_embedding") or {}
    if real.get("ok"):
        lines.append(
            f"Real embedding dataset `{real.get('dataset_name')}` from `{real.get('source_url')}` "
            f"SHA-256 `{real.get('sha256')}`, file **{real.get('file_bytes', 0)} bytes**, "
            f"source train **{real.get('source_train_count')}** × **{real.get('source_dim')}d**."
        )
        lines.append("")
    elif real.get("attempted"):
        lines.append(
            f"Real embedding download failed: `{real.get('error', 'unknown error')}`."
        )
        lines.append("")
    scaling = results.get("scaling_curve") or {}
    for n_key, block in (scaling.get("by_n") or {}).items():
        lines.append(f"## Scaling `hard_intrinsic` N={n_key}")
        lines.append("")
        lines.extend(_render_v7_dataset(block))
    real_block = results.get("real_public")
    if real_block is not None:
        lines.append("## Public `glove-100-angular`")
        lines.append("")
        lines.extend(_render_v7_dataset(real_block))
    million = results.get("million_crossover")
    if million is not None:
        lines.extend(_render_v8_million(million))
    crossover = results.get("crossover") or {}
    if crossover:
        lines.append("## Compiled scale crossover vs 1-bit and 4-bit scans")
        lines.append("")
        lines.append(
            f"Above the exact-scan floor, BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
            f"**{crossover.get('budget_win_vs_upfront_above_floor', 0)}/"
            f"{crossover.get('above_floor_cells', 0)}** cells and beat UpfrontSQ4ExactSIMD p50 in "
            f"**{crossover.get('budget_win_vs_sq4_above_floor', 0)}/"
            f"{crossover.get('above_floor_cells', 0)}** cells."
        )
        lines.append("")
        if million is not None:
            lines.append(
                f"At 1M, BudgetQuantHNSW beat UpfrontQuantExactSIMD p50 in "
                f"**{crossover.get('million_budget_beats_upfront', 0)}/"
                f"{crossover.get('million_cells', 0)}** cells and beat UpfrontSQ4ExactSIMD in "
                f"**{crossover.get('million_budget_beats_sq4', 0)}/"
                f"{crossover.get('million_cells', 0)}** cells."
            )
            lines.append("")
        first_b = crossover.get("first_budget_win_vs_upfront")
        if first_b:
            lines.append(
                f"First above-floor BudgetQuantHNSW win vs UpfrontQuantExactSIMD: "
                f"N={first_b['n_vectors']} {first_b['predicate_type']}/{first_b['regime']}/"
                f"s={first_b['selectivity']} "
                f"(Budget {first_b['budget_p50_ms']:.3f} ms vs Upfront {first_b['upfront_p50_ms']:.3f} ms)."
            )
        else:
            lines.append(
                "BudgetQuantHNSW never beat UpfrontQuantExactSIMD p50 above the exact-scan floor."
            )
        lines.append("")
    if results.get("verdict"):
        lines.append("## Honest verdict")
        lines.append("")
        for item in results["verdict"]:
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines)


def render_v10_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    isa = meta.get("isa") or {}
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v10 Benchmark Report")
    lines.append("")
    lines.append(
        f"v10 compiled C99 suite: methods `{', '.join(meta.get('methods', []))}`. "
        f"Scale N=`{', '.join(str(n) for n in meta.get('scale_ns', []))}`. "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**. "
        f"C99 flags `{meta.get('c99_compile_flags', '')}`."
    )
    lines.append("")
    simd = meta.get("cpu_simd") or {}
    lines.append(
        f"CPU `{meta.get('cpu_model', 'unknown')}`. Host SIMD flags: "
        f"AVX2=**{simd.get('avx2', False)}**, AVX-512=**{simd.get('avx512', simd.get('avx512f', False))}**, "
        f"FMA=**{simd.get('fma', False)}**, POPCNT=**{simd.get('popcnt', False)}**."
    )
    lines.append("")
    lines.append(
        f"ISA runtime: flags `{isa.get('isa_flags', '')}` "
        f"({', '.join(isa.get('isa_flag_names') or []) or 'none'}); "
        f"FastScan AVX2 vpshufb path **{isa.get('fastscan_uses_avx2', False)}**. "
        f"Calibrated surviving-candidate budget is `|A|` after measuring that smaller caps missed 0.98 recall; "
        f"CLI default floor **{meta.get('yield_budget', 0)}**, density threshold θ=**{meta.get('theta', 0.125)}**, "
        f"rerank R=**{meta.get('rerank_k', 0)}**."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", TIMING_FALLBACK))
    lines.append("")
    real = meta.get("real_embedding") or {}
    if real.get("ok"):
        lines.append(
            f"Real embedding dataset `{real.get('dataset_name')}` from `{real.get('source_url')}` "
            f"SHA-256 `{real.get('sha256')}`, file **{real.get('file_bytes', 0)} bytes**, "
            f"source train **{real.get('source_train_count')}** × **{real.get('source_dim')}d**."
        )
        lines.append("")
    elif real.get("attempted"):
        lines.append(f"Real embedding download failed: `{real.get('error', 'unknown error')}`.")
        lines.append("")
    scaling = results.get("scaling_curve") or {}
    for n_key, block in (scaling.get("by_n") or {}).items():
        bmeta = block.get("meta", {})
        lines.append(f"## Scaling `hard_intrinsic` N={n_key}")
        lines.append("")
        lines.append(
            f"HNSW build wall/CPU **{bmeta.get('build_wall_s', 0.0):.2f}s / "
            f"{bmeta.get('build_cpu_s', 0.0):.2f}s**. "
            f"MaskSwitched-IVF build wall/CPU **{bmeta.get('ivf_build_wall_s', 0.0):.2f}s / "
            f"{bmeta.get('ivf_build_cpu_s', 0.0):.2f}s** "
            f"(K={bmeta.get('ivf_k_clusters', 0)})."
        )
        lines.append("")
        lines.extend(_render_v7_dataset(block))
    real_block = results.get("real_public")
    if real_block is not None:
        lines.append("## Public `glove-100-angular`")
        lines.append("")
        lines.extend(_render_v7_dataset(real_block))
    million = results.get("million_crossover")
    if million is not None:
        mmeta = million["meta"]
        lines.append("## Real 1M compiled crossover")
        lines.append("")
        lines.append(
            f"N=**{mmeta['n_vectors']}**, D=**{mmeta['dim']}**, Q=**{mmeta['n_queries']}**, "
            f"`hard_intrinsic`, equality predicates. HNSW build **{mmeta.get('build_wall_s', 0.0):.2f}s**. "
            f"MaskSwitched-IVF build **{mmeta.get('ivf_build_wall_s', 0.0):.2f}s** "
            f"(K={mmeta.get('ivf_k_clusters', 0)})."
        )
        lines.append("")
        lines.extend(_render_v7_dataset(million)[1:])
    crossover = results.get("crossover") or {}
    if crossover:
        lines.append("## MaskSwitched-IVF vs compiled scans, graphs, and ablations")
        lines.append("")
        lines.append(
            f"MaskSwitchedIVF beat ExactSIMD p50 in "
            f"**{crossover.get('ivf_win_vs_exact', 0)}/{crossover.get('n_cells', 0)}** cells, "
            f"beat UpfrontSQ4FastScan in "
            f"**{crossover.get('ivf_win_vs_fastscan', 0)}/{crossover.get('n_cells', 0)}**, "
            f"and beat BudgetQuantHNSW in "
            f"**{crossover.get('ivf_win_vs_budget', 0)}/{crossover.get('n_cells', 0)}**."
        )
        lines.append("")
        lines.append(
            f"Density-switch beat always-FastScan p50 in "
            f"**{crossover.get('switch_win_vs_always_fastscan', 0)}/{crossover.get('n_cells', 0)}** cells; "
            f"at 1%–5% selectivity in "
            f"**{crossover.get('low_sel_switch_beats_always_fastscan', 0)}/"
            f"{crossover.get('low_sel_cells', 0)}** cells."
        )
        lines.append("")
        if million is not None:
            lines.append(
                f"At 1M, MaskSwitchedIVF beat ExactSIMD p50 in "
                f"**{crossover.get('million_ivf_beats_exact', 0)}/"
                f"{crossover.get('million_cells', 0)}** cells. "
                f"Among 5%–25% cells with Recall@10 ≥ 0.98, speedup ≥2× ExactSIMD in "
                f"**{crossover.get('million_mid_speedup_ge_2x', 0)}** and ≥5× in "
                f"**{crossover.get('million_mid_speedup_ge_5x', 0)}**."
            )
            lines.append("")
    if results.get("verdict"):
        lines.append("## Honest verdict")
        lines.append("")
        for item in results["verdict"]:
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines)


def _fmt_pareto_cell(point: dict[str, Any] | None) -> str:
    if not point:
        return "—"
    flag = "" if point.get("achieved", True) else " miss"
    return (
        f"{point['p50_ms']:.3f} ms / {point['speedup_vs_exact']:.2f}× / "
        f"minR {point['min_recall']:.3f}{flag}"
    )


def _render_winner_matrix(title: str, matrix: dict[str, Any], row_label: str) -> list[str]:
    lines = [f"## {title}", ""]
    tiers = []
    cells = matrix.get("cells") or {}
    if cells:
        first = next(iter(cells.values()))
        tiers = list((first.get("tiers") or {}).keys())
    header = f"| {row_label} | N | " + " | ".join(f"R≥{t}" for t in tiers) + " |"
    lines.append(header)
    lines.append("|" + "---|" * (2 + len(tiers)))
    for row_id, row in cells.items():
        wins = (matrix.get("winners") or {}).get(row_id) or {}
        bits = []
        for tier in tiers:
            win = wins.get(tier)
            if not win:
                bits.append("none")
            else:
                bits.append(f"{win['method']} {win['p50_ms']:.3f} ms")
        lines.append(
            f"| {row_id} | {row.get('n_vectors')} | " + " | ".join(bits) + " |"
        )
    lines.append("")
    return lines


def render_v11_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    isa = meta.get("isa") or {}
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v11 Benchmark Report")
    lines.append("")
    lines.append(
        f"v11 Dimension × k × Recall Pareto sweep: methods `{', '.join(meta.get('methods', []))}`. "
        f"D=`{', '.join(str(d) for d in meta.get('dims', []))}`, "
        f"k=`{', '.join(str(k) for k in meta.get('ks', []))}`, "
        f"N={meta.get('n_vectors')} (N={meta.get('n_vectors_2048')} at D=2048). "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**."
    )
    lines.append("")
    simd = meta.get("cpu_simd") or {}
    lines.append(
        f"CPU `{meta.get('cpu_model', 'unknown')}`. Host SIMD flags: "
        f"AVX2=**{simd.get('avx2', False)}**, AVX-512=**{simd.get('avx512', simd.get('avx512f', False))}**, "
        f"FMA=**{simd.get('fma', False)}**, POPCNT=**{simd.get('popcnt', False)}**."
    )
    lines.append("")
    lines.append(
        f"ISA runtime: flags `{isa.get('isa_flags', '')}` "
        f"({', '.join(isa.get('isa_flag_names') or []) or 'none'}); "
        f"FastScan AVX2 vpshufb path **{isa.get('fastscan_uses_avx2', False)}**. "
        f"C99 flags `{meta.get('c99_compile_flags', '')}`."
    )
    lines.append("")
    lines.append(
        meta.get(
            "timing_boundary",
            "Timing includes runtime predicate evaluation.",
        )
    )
    lines.append("")
    disk = results.get("disk_check") or {}
    if disk:
        lines.append(
            f"MaskSwitchedIVF on-disk raw/compressed at N={disk.get('n_vectors')} "
            f"D={disk.get('dim')}: **{disk.get('raw_bytes')} / {disk.get('compressed_bytes')}** "
            f"(**{disk.get('ratio_vs_fp32_raw', 0.0):.3f}×** raw FP32)."
        )
        lines.append("")
    matrices = results.get("matrices") or {}
    lines.extend(
        _render_winner_matrix(
            "Dimension × Recall Pareto Winner Matrix (k=10)",
            matrices.get("d_recall") or {},
            "D",
        )
    )
    lines.extend(
        _render_winner_matrix(
            "k × Recall Pareto Winner Matrix (D=384)",
            matrices.get("k_recall") or {},
            "k",
        )
    )
    methods = list(meta.get("methods") or [])
    for title, matrix, label in (
        ("D × Recall method detail", matrices.get("d_recall") or {}, "D"),
        ("k × Recall method detail", matrices.get("k_recall") or {}, "k"),
    ):
        lines.append(f"## {title}")
        lines.append("")
        cells = matrix.get("cells") or {}
        for row_id, row in cells.items():
            lines.append(
                f"### {label}={row_id} N={row.get('n_vectors')} k={row.get('k')} "
                f"HNSW build {row.get('build_wall_s', 0.0):.2f}s "
                f"IVF build {row.get('ivf_build_wall_s', 0.0):.2f}s"
            )
            lines.append("")
            lines.append(
                "| Method | "
                + " | ".join(f"R≥{t} p50 / speedup / minR" for t in (row.get("tiers") or {}))
                + " | RAM bytes | Disk raw / compressed | Disk vs FP32 |"
            )
            n_tiers = len(row.get("tiers") or {})
            lines.append("|---|" + "---:|" * (n_tiers + 3))
            ram = row.get("ram") or {}
            storage = row.get("storage") or {}
            for method in methods:
                bits = []
                for tier, by_method in (row.get("tiers") or {}).items():
                    bits.append(_fmt_pareto_cell(by_method.get(method)))
                    _ = tier
                ram_b = (ram.get(method) or {}).get("bytes", 0)
                disk_m = storage.get(method) or {}
                lines.append(
                    f"| {method} | "
                    + " | ".join(bits)
                    + f" | {ram_b} | {disk_m.get('raw_bytes', 0)} / {disk_m.get('compressed_bytes', 0)} | "
                    f"{disk_m.get('ratio_vs_fp32_raw', 0.0):.3f}× |"
                )
            lines.append("")
    extra = results.get("optional_200k_768")
    if extra:
        lines.append("## Optional N=200K D=768 k=10")
        lines.append("")
        sweep = extra["by_k"]["10"]
        lines.append(
            f"HNSW build **{extra['meta']['build_wall_s']:.2f}s**, "
            f"IVF build **{extra['meta']['ivf_build_wall_s']:.2f}s**."
        )
        lines.append("")
        for tier, win in sweep["winners"].items():
            if win:
                lines.append(
                    f"- R≥{tier}: **{win['method']}** {win['p50_ms']:.3f} ms "
                    f"({win['speedup_vs_exact']:.2f}× ExactSIMD)"
                )
        lines.append("")
    if results.get("verdict"):
        lines.append("## Honest verdict")
        lines.append("")
        for item in results["verdict"]:
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines)


def render_v12_report(results: dict[str, Any]) -> str:
    meta = results["meta"]
    isa = meta.get("isa") or {}
    lines: list[str] = []
    lines.append("# Filtered ANN Lab — v12 Benchmark Report")
    lines.append("")
    lines.append(
        f"v12 real-world VectorDB filtered-retrieval scenarios: methods "
        f"`{', '.join(meta.get('methods', []))}`. "
        f"Scenarios `{', '.join(meta.get('scenarios', []))}`. "
        f"D=`{', '.join(str(d) for d in meta.get('dims', []))}`, "
        f"N={meta.get('n_vectors')}, k={meta.get('k')}. "
        f"Wall time **{meta.get('wall_seconds', 0.0):.2f}s**."
    )
    lines.append("")
    simd = meta.get("cpu_simd") or {}
    lines.append(
        f"CPU `{meta.get('cpu_model', 'unknown')}`. Host SIMD flags: "
        f"AVX2=**{simd.get('avx2', False)}**, AVX-512=**{simd.get('avx512', simd.get('avx512f', False))}**, "
        f"FMA=**{simd.get('fma', False)}**, POPCNT=**{simd.get('popcnt', False)}**."
    )
    lines.append("")
    lines.append(
        f"ISA runtime: flags `{isa.get('isa_flags', '')}` "
        f"({', '.join(isa.get('isa_flag_names') or []) or 'none'}); "
        f"FastScan AVX2 vpshufb path **{isa.get('fastscan_uses_avx2', False)}**. "
        f"C99 flags `{meta.get('c99_compile_flags', '')}`."
    )
    lines.append("")
    lines.append(meta.get("timing_boundary", "Filter evaluation and ANN search are timed separately."))
    lines.append("")
    lines.append("## Real-World Scenario Winner Table")
    lines.append("")
    lines.append(
        "| Scale | Scenario | Variant | R tier | mean |S| | sel | Filter p50 ms | Winner | Winner p50 / minR | Router p50 / minR / route |"
    )
    lines.append("|---|---|---|---|---:|---:|---:|---|---|---|")
    for row in results.get("winner_table") or []:
        lines.append(
            f"| {row['scale']} | `{row['scenario']}` | {row['variant']} | {row['recall_tier']} | "
            f"{row['mean_n_match']:.0f} | {row['mean_selectivity']:.4f} | {row['filter_p50_ms']:.3f} | "
            f"{row['winner']} | {row['winner_p50_ms']:.3f} / {row['winner_min_recall']:.3f} | "
            f"{row['router_p50_ms']:.3f} / {row['router_min_recall']:.3f} / {row.get('router_route', '')} |"
        )
    lines.append("")
    for scale_key, scale in (results.get("scales") or {}).items():
        sm = scale.get("meta") or {}
        lines.append(
            f"## Scale `{scale_key}` (N={sm.get('n_vectors')}, D={sm.get('dim')}, Q={sm.get('n_queries')})"
        )
        lines.append("")
        lines.append(
            f"HNSW build sum **{sm.get('hnsw_build_wall_s', 0.0):.2f}s**, "
            f"IVF build sum **{sm.get('ivf_build_wall_s', 0.0):.2f}s**."
        )
        lines.append("")
        agg = scale.get("aggregate") or {}
        for tier, by_method in agg.items():
            lines.append(f"### Aggregate R≥{tier}")
            lines.append("")
            lines.append(
                "| Method | mean Recall@10 | min Recall@10 | ANN p50 ms | ANN p95 ms | ANN p99 ms | CPU p50 ms | Filter p50 ms | E2E p50 ms | Holds target |"
            )
            lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|")
            for method, row in by_method.items():
                lines.append(
                    f"| {method} | {row['mean_recall']:.3f} | {row['min_recall']:.3f} | "
                    f"{row['mean_p50_ms']:.3f} | {row['mean_p95_ms']:.3f} | {row['mean_p99_ms']:.3f} | "
                    f"{row['mean_cpu_p50_ms']:.3f} | {row['mean_filter_p50_ms']:.3f} | "
                    f"{row['mean_e2e_p50_ms']:.3f} | {row['holds_target']} |"
                )
            lines.append("")
            vs = (scale.get("router_vs_static") or {}).get(tier) or {}
            lines.append(
                f"Router holds target: **{vs.get('router_holds_target')}**. "
                f"Matches or beats every static method on aggregate p50: "
                f"**{vs.get('beats_or_matches_every_static')}**."
            )
            lines.append("")
        for scenario, block in (scale.get("scenarios") or {}).items():
            bm = block.get("meta") or {}
            lines.append(
                f"### `{scenario}` HNSW {bm.get('build_wall_s', 0.0):.2f}s / "
                f"IVF {bm.get('ivf_build_wall_s', 0.0):.2f}s / "
                f"unfiltered R={bm.get('unfiltered_recall', 0.0):.3f}"
            )
            lines.append("")
            ram = (block.get("ram") or {}).get("by_method") or {}
            storage = (block.get("storage") or {}).get("by_method") or {}
            lines.append("| Method | RAM bytes | Disk raw / compressed | Disk vs FP32 |")
            lines.append("|---|---:|---:|---:|")
            for method in meta.get("methods") or []:
                disk = storage.get(method) or {}
                lines.append(
                    f"| {method} | {(ram.get(method) or {}).get('bytes', 0)} | "
                    f"{disk.get('raw_bytes', 0)} / {disk.get('compressed_bytes', 0)} | "
                    f"{disk.get('ratio_vs_fp32_raw', 0.0):.3f}× |"
                )
            lines.append("")
            for variant, vblock in (block.get("variants") or {}).items():
                filt = vblock.get("filter") or {}
                lines.append(
                    f"#### {variant}: filter p50/p95/p99 "
                    f"**{filt.get('p50_ms', 0.0):.3f} / {filt.get('p95_ms', 0.0):.3f} / "
                    f"{filt.get('p99_ms', 0.0):.3f} ms**, "
                    f"mean `|S|` **{filt.get('mean_n_match', 0.0):.0f}**, "
                    f"selectivity **{filt.get('mean_selectivity', 0.0):.4f}**"
                )
                lines.append("")
                lines.append(
                    "| Tier | Method | Recall@10 | min R | p50 ms | p95 ms | p99 ms | CPU p50 ms |"
                )
                lines.append("|---|---|---:|---:|---:|---:|---:|---:|")
                for tier, tblock in (vblock.get("tiers") or {}).items():
                    for method, cell in (tblock.get("methods") or {}).items():
                        lines.append(
                            f"| {tier} | {method} | {cell['recall']:.3f} | {cell['min_recall']:.3f} | "
                            f"{cell['p50_ms']:.3f} | {cell['p95_ms']:.3f} | {cell['p99_ms']:.3f} | "
                            f"{cell.get('cpu_p50_ms', 0.0):.3f} |"
                        )
                lines.append("")
    if results.get("verdict"):
        lines.append("## Honest verdict")
        lines.append("")
        for item in results["verdict"]:
            lines.append(f"- {item}")
        lines.append("")
    return "\n".join(lines)


def render_report(results: dict[str, Any]) -> str:
    version = results.get("meta", {}).get("version")
    if version == "v12":
        return render_v12_report(results)
    if version == "v11":
        return render_v11_report(results)
    if version == "v10":
        return render_v10_report(results)
    if version == "v9":
        return render_v9_report(results)
    if version == "v8" or "million_crossover" in results:
        return render_v8_report(results)
    if version == "v7" or "million_probe" in results or "scaling_curve" in results and "crossover" in results:
        return render_v7_report(results)
    if version == "v6" or "hard_intrinsic" in results and "real_public" in results:
        return render_v6_report(results)
    if version == "v5" or "trigger_ablation" in results:
        return render_v5_report(results)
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
