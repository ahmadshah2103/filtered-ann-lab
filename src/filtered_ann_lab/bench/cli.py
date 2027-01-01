"""CLI entry point: filtered-ann-bench."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from filtered_ann_lab.bench.report import write_report
from filtered_ann_lab.bench.runner import run_benchmark
from filtered_ann_lab.workloads.predicates import PREDICATE_TYPES


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="filtered-ann-bench",
        description=(
            "Benchmark CostBoundedAdaptiveHNSW against ExactSIMD / PostFilter / Bitset / "
            "ACORN-1 / RACORN-1 on general equality, range, and compound predicates."
        ),
    )
    p.add_argument("--n-vectors", type=int, default=50_000)
    p.add_argument("--dim", type=int, default=384)
    p.add_argument("--queries", type=int, default=10)
    p.add_argument("--k", type=int, default=10)
    p.add_argument("--m", type=int, default=16)
    p.add_argument("--ef-construction", type=int, default=200)
    p.add_argument("--ef-search", type=int, default=100)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--exact-scan-threshold", type=int, default=None)
    p.add_argument("--work-budget-alpha", type=float, default=1.0)
    p.add_argument("--output", type=str, default="benchmarks/latest_report.md")
    p.add_argument("--json-output", type=str, default=None)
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
    )
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    print(
        f"N={args.n_vectors} D={args.dim} Q={args.queries}  "
        f"build={results['meta']['build_seconds']:.2f}s  "
        f"wall={results['meta']['wall_seconds']:.2f}s  "
        f"unfiltered_recall={results['meta']['unfiltered_recall']:.4f}  "
        f"RAM+EMA={results['ram']['ema_ratio']:.3f}x"
    )
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
