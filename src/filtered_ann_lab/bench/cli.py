"""CLI entry point: filtered-ann-bench."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from filtered_ann_lab.bench.archive import write_run_archive
from filtered_ann_lab.bench.report import render_report, write_report
from filtered_ann_lab.bench.runner import run_benchmark
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES
from filtered_ann_lab.workloads.vectors import DATASET_KINDS


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="filtered-ann-bench",
        description=(
            "Benchmark AtlasAdaptiveHNSW v4 and BitmapPrunedIVF-RaBitQ / SOAR-BitmapIVF-RaBitQ "
            "against ExactSIMD / PostFilter / Bitset / ACORN-1 / RACORN-1 / CostBounded v2–v3."
        ),
    )
    p.add_argument("--n-vectors", type=int, default=50_000)
    p.add_argument("--dim", type=int, default=384)
    p.add_argument("--queries", type=int, default=50)
    p.add_argument("--k", type=int, default=10)
    p.add_argument("--m", type=int, default=16)
    p.add_argument("--ef-construction", type=int, default=200)
    p.add_argument("--ef-search", type=int, default=100)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--exact-scan-threshold", type=int, default=None)
    p.add_argument("--work-budget-alpha", type=float, default=1.0)
    p.add_argument("--sidecar-kind", type=str, default="binary", choices=("binary", "sq4", "sq8"))
    p.add_argument("--rerank-k", type=int, default=4000)
    p.add_argument("--output", type=str, default="benchmarks/latest_report.md")
    p.add_argument("--json-output", type=str, default=None)
    p.add_argument("--run-root", type=str, default="benchmarks/runs")
    p.add_argument("--version-tag", type=str, default="v4")
    p.add_argument("--no-archive", action="store_true")
    p.add_argument(
        "--datasets",
        type=str,
        default=",".join(DATASET_KINDS),
        help="Comma-separated subset of clustered,hard_intrinsic",
    )
    p.add_argument(
        "--predicate-types",
        type=str,
        default=",".join(PREDICATE_TYPES),
        help="Comma-separated subset of equality,range,compound",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.n_vectors > 1_000_000:
        print("n-vectors is capped at 1,000,000", file=sys.stderr)
        return 2
    ptypes = tuple(t.strip() for t in args.predicate_types.split(",") if t.strip())
    datasets = tuple(t.strip() for t in args.datasets.split(",") if t.strip())
    results = run_benchmark(
        n_vectors=args.n_vectors,
        dim=args.dim,
        n_queries=args.queries,
        k=args.k,
        m=args.m,
        ef_construction=args.ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        exact_scan_threshold=args.exact_scan_threshold,
        predicate_types=ptypes,
        work_budget_alpha=args.work_budget_alpha,
        datasets=datasets,
        sidecar_kind=args.sidecar_kind,
        rerank_k=args.rerank_k,
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version=args.version_tag,
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"N={args.n_vectors} D={args.dim} Q={args.queries}  "
        f"build={results['meta']['build_seconds']:.2f}s  "
        f"wall={results['meta']['wall_seconds']:.2f}s  "
        f"datasets={','.join(datasets)}"
    )
    for kind, block in results["datasets"].items():
        print(
            f"  {kind}: unfiltered_recall={block['meta']['unfiltered_recall']:.4f}  "
            f"RAM+Quant={block['ram']['quant_ratio']:.3f}x  "
            f"RAM+Atlas={block['ram'].get('atlas_ratio', 0.0):.3f}x  "
            f"IVF={block['ram'].get('ivf_bytes', 0)}B  "
            f"r_hw={block['meta']['r_hw']:.3f}  alpha_lat={block['meta']['alpha_lat']:.3f}"
        )
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
