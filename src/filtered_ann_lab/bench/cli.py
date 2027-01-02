"""CLI entry point: filtered-ann-bench."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from filtered_ann_lab.bench.archive import write_run_archive
from filtered_ann_lab.bench.report import render_report, write_report
from filtered_ann_lab.bench.runner import run_benchmark
from filtered_ann_lab.bench.v5 import run_v5_benchmark
from filtered_ann_lab.bench.v6 import run_v6_benchmark
from filtered_ann_lab.bench.v7 import run_v7_benchmark
from filtered_ann_lab.bench.v8 import run_v8_benchmark
from filtered_ann_lab.bench.v9 import run_v9_benchmark
from filtered_ann_lab.bench.v10 import run_v10_benchmark
from filtered_ann_lab.bench.v11 import run_v11_benchmark
from filtered_ann_lab.bench.v12 import run_v12_benchmark
from filtered_ann_lab.bench.v14 import render_v14_report, run_v14_benchmark, write_v14_archive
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
    p.add_argument(
        "--suite",
        type=str,
        default="v4",
        choices=("v4", "v5", "v6", "v7", "v8", "v9", "v10", "v11", "v12", "v14"),
    )
    p.add_argument("--dims", type=str, default="128,384,768,1536,2048")
    p.add_argument("--ks", type=str, default="1,10,50,100")
    p.add_argument("--n-vectors-2048", type=int, default=100_000)
    p.add_argument("--k-sweep-dim", type=int, default=384)
    p.add_argument("--run-200k-768", action="store_true")
    p.add_argument(
        "--scenarios",
        type=str,
        default="multi_tenant_acl,ecommerce_compound,time_window_drift,multilabel_and_not,geo_compliance",
    )
    p.add_argument("--yield-budget", type=int, default=8000)
    p.add_argument("--theta", type=float, default=0.125)
    p.add_argument("--million-n", type=int, default=1_000_000)
    p.add_argument("--million-dim", type=int, default=128)
    p.add_argument("--million-queries", type=int, default=30)
    p.add_argument("--million-ef-construction", type=int, default=128)
    p.add_argument("--skip-million", action="store_true")
    p.add_argument("--skip-probe", action="store_true")
    p.add_argument("--probe-n", type=int, default=1_000_000)
    p.add_argument("--probe-queries", type=int, default=20)
    p.add_argument("--skip-real", action="store_true")
    p.add_argument("--real-cache-dir", type=str, default=None)
    p.add_argument("--scale-queries", type=int, default=30)
    p.add_argument("--scale-ns", type=str, default="50000,100000,200000")
    p.add_argument("--scale-ef-construction", type=int, default=128)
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


def _run_v5(args: argparse.Namespace) -> int:
    scale_ns = tuple(int(x.strip()) for x in args.scale_ns.split(",") if x.strip())
    results = run_v5_benchmark(
        ablation_n=args.n_vectors,
        ablation_q=args.queries,
        scale_q=args.scale_queries,
        dim=args.dim,
        seed=args.seed,
        scale_ns=scale_ns,
        ablation_ef_construction=args.ef_construction,
        scale_ef_construction=args.scale_ef_construction,
        ef_search=args.ef_search,
        m=args.m,
        k=args.k,
        sidecar_kind=args.sidecar_kind,
        rerank_k=args.rerank_k,
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    version = "v5"
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version=version,
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v5 ablation N={args.n_vectors} D={args.dim} Q={args.queries}  "
        f"scale_ns={','.join(str(n) for n in scale_ns)}  "
        f"wall={results['meta']['wall_seconds']:.2f}s"
    )
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v6(args: argparse.Namespace) -> int:
    results = run_v6_benchmark(
        n_vectors=args.n_vectors,
        dim=args.dim,
        n_queries=args.queries,
        k=args.k,
        m=args.m,
        ef_construction=args.ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        exact_scan_threshold=args.exact_scan_threshold,
        sidecar_kind=args.sidecar_kind,
        rerank_k=args.rerank_k,
        run_real=not args.skip_real,
        real_cache_dir=args.real_cache_dir,
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    version = "v6"
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version=version,
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v6 N={args.n_vectors} D={args.dim} Q={args.queries}  "
        f"wall={results['meta']['wall_seconds']:.2f}s"
    )
    real = results["meta"].get("real_embedding") or {}
    if real.get("ok"):
        print(
            f"  real: {real.get('dataset_name')} {real.get('source_url')} "
            f"sha256={real.get('sha256')}"
        )
    elif real.get("attempted"):
        print(f"  real: FAILED {real.get('error')}")
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v7(args: argparse.Namespace) -> int:
    scale_ns = tuple(int(x.strip()) for x in args.scale_ns.split(",") if x.strip())
    results = run_v7_benchmark(
        n_vectors=args.n_vectors,
        dim=args.dim,
        n_queries=args.queries,
        scale_queries=args.scale_queries,
        k=args.k,
        m=args.m,
        ef_construction=args.ef_construction,
        scale_ef_construction=args.scale_ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        scale_ns=scale_ns,
        exact_scan_threshold=args.exact_scan_threshold,
        sidecar_kind=args.sidecar_kind,
        rerank_k=args.rerank_k,
        run_real=not args.skip_real,
        run_probe=not args.skip_probe,
        probe_n=args.probe_n,
        probe_queries=args.probe_queries,
        real_cache_dir=args.real_cache_dir,
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    version = "v7"
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version=version,
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v7 scale_ns={','.join(str(n) for n in scale_ns)} D={args.dim}  "
        f"wall={results['meta']['wall_seconds']:.2f}s"
    )
    real = results["meta"].get("real_embedding") or {}
    if real.get("ok"):
        print(
            f"  real: {real.get('dataset_name')} {real.get('source_url')} "
            f"sha256={real.get('sha256')}"
        )
    elif real.get("attempted"):
        print(f"  real: FAILED {real.get('error')}")
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v8(args: argparse.Namespace) -> int:
    scale_ns = tuple(int(x.strip()) for x in args.scale_ns.split(",") if x.strip())
    results = run_v8_benchmark(
        n_vectors=args.n_vectors,
        dim=args.dim,
        n_queries=args.queries,
        scale_queries=args.scale_queries,
        k=args.k,
        m=args.m,
        ef_construction=args.ef_construction,
        scale_ef_construction=args.scale_ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        scale_ns=scale_ns,
        exact_scan_threshold=args.exact_scan_threshold,
        rerank_k=args.rerank_k,
        run_real=not args.skip_real,
        run_million=not args.skip_million,
        million_n=args.million_n,
        million_dim=args.million_dim,
        million_queries=args.million_queries,
        million_ef_construction=args.million_ef_construction,
        real_cache_dir=args.real_cache_dir,
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    version = "v8"
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version=version,
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v8 scale_ns={','.join(str(n) for n in scale_ns)} D={args.dim}  "
        f"wall={results['meta']['wall_seconds']:.2f}s"
    )
    real = results["meta"].get("real_embedding") or {}
    if real.get("ok"):
        print(
            f"  real: {real.get('dataset_name')} {real.get('source_url')} "
            f"sha256={real.get('sha256')}"
        )
    elif real.get("attempted"):
        print(f"  real: FAILED {real.get('error')}")
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v9(args: argparse.Namespace) -> int:
    scale_ns = tuple(int(x.strip()) for x in args.scale_ns.split(",") if x.strip())
    results = run_v9_benchmark(
        n_vectors=args.n_vectors,
        dim=args.dim,
        n_queries=args.queries,
        scale_queries=args.scale_queries,
        k=args.k,
        m=args.m,
        ef_construction=args.ef_construction,
        scale_ef_construction=args.scale_ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        scale_ns=scale_ns,
        exact_scan_threshold=args.exact_scan_threshold,
        rerank_k=args.rerank_k,
        run_real=not args.skip_real,
        run_million=not args.skip_million,
        million_n=args.million_n,
        million_dim=args.million_dim,
        million_queries=args.million_queries,
        million_ef_construction=args.million_ef_construction,
        real_cache_dir=args.real_cache_dir,
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    version = "v9"
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version=version,
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v9 scale_ns={','.join(str(n) for n in scale_ns)} D={args.dim}  "
        f"wall={results['meta']['wall_seconds']:.2f}s"
    )
    isa = results["meta"].get("isa") or {}
    print(
        f"  ISA flags={isa.get('isa_flags')} names={isa.get('isa_flag_names')} "
        f"fastscan_avx2={isa.get('fastscan_uses_avx2')} "
        f"c99_flags={results['meta'].get('c99_compile_flags')}"
    )
    real = results["meta"].get("real_embedding") or {}
    if real.get("ok"):
        print(
            f"  real: {real.get('dataset_name')} {real.get('source_url')} "
            f"sha256={real.get('sha256')}"
        )
    elif real.get("attempted"):
        print(f"  real: FAILED {real.get('error')}")
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v10(args: argparse.Namespace) -> int:
    scale_ns = tuple(int(x.strip()) for x in args.scale_ns.split(",") if x.strip())
    results = run_v10_benchmark(
        n_vectors=args.n_vectors,
        dim=args.dim,
        n_queries=args.queries,
        scale_queries=args.scale_queries,
        k=args.k,
        m=args.m,
        ef_construction=args.ef_construction,
        scale_ef_construction=args.scale_ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        scale_ns=scale_ns,
        exact_scan_threshold=args.exact_scan_threshold,
        rerank_k=args.rerank_k,
        yield_budget=args.yield_budget,
        theta=args.theta,
        run_real=not args.skip_real,
        run_million=not args.skip_million,
        million_n=args.million_n,
        million_dim=args.million_dim,
        million_queries=args.million_queries,
        million_ef_construction=args.million_ef_construction,
        real_cache_dir=args.real_cache_dir,
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    version = "v10"
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version=version,
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v10 scale_ns={','.join(str(n) for n in scale_ns)} D={args.dim}  "
        f"wall={results['meta']['wall_seconds']:.2f}s"
    )
    isa = results["meta"].get("isa") or {}
    print(
        f"  ISA flags={isa.get('isa_flags')} names={isa.get('isa_flag_names')} "
        f"fastscan_avx2={isa.get('fastscan_uses_avx2')} "
        f"c99_flags={results['meta'].get('c99_compile_flags')}"
    )
    real = results["meta"].get("real_embedding") or {}
    if real.get("ok"):
        print(
            f"  real: {real.get('dataset_name')} {real.get('source_url')} "
            f"sha256={real.get('sha256')}"
        )
    elif real.get("attempted"):
        print(f"  real: FAILED {real.get('error')}")
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v11(args: argparse.Namespace) -> int:
    dims = tuple(int(x.strip()) for x in args.dims.split(",") if x.strip())
    ks = tuple(int(x.strip()) for x in args.ks.split(",") if x.strip())
    n_vectors = 100_000 if args.n_vectors == 50_000 else args.n_vectors
    results = run_v11_benchmark(
        n_vectors=n_vectors,
        n_vectors_2048=args.n_vectors_2048,
        dims=dims,
        ks=ks,
        n_queries=args.queries,
        m=args.m,
        ef_construction=args.scale_ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        k_sweep_dim=args.k_sweep_dim,
        run_200k_768=bool(args.run_200k_768),
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version="v11",
            day="20270102",
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v11 dims={','.join(str(d) for d in dims)} ks={','.join(str(k) for k in ks)} "
        f"N={n_vectors} wall={results['meta']['wall_seconds']:.2f}s"
    )
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v14(args: argparse.Namespace) -> int:
    n_queries = 16 if args.queries == 50 else args.queries
    results = run_v14_benchmark(
        n_queries=n_queries,
        k=args.k,
        seed=args.seed,
        data_dir=args.real_cache_dir,
    )
    report_md = render_v14_report(results)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(report_md, encoding="utf-8")
    print(f"Wrote {out}")
    if not args.no_archive:
        run_dir = write_v14_archive(results, report_md, Path(args.run_root))
        print(f"Archived immutable run to {run_dir}")
    print(f"v14 Q={n_queries} k={args.k} wall={results['meta']['wall_seconds']:.2f}s")
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def _run_v12(args: argparse.Namespace) -> int:
    dims = tuple(int(x.strip()) for x in args.dims.split(",") if x.strip())
    # v12 default dims are the LLM embedding widths, not the v11 sweep list.
    if args.dims == "128,384,768,1536,2048":
        dims = (768, 1536)
    scenarios = tuple(x.strip() for x in args.scenarios.split(",") if x.strip())
    n_vectors = 100_000 if args.n_vectors == 50_000 else args.n_vectors
    n_queries = 12 if args.queries == 50 else args.queries
    results = run_v12_benchmark(
        n_vectors=n_vectors,
        dims=dims,
        scenarios=scenarios,
        n_queries=n_queries,
        k=args.k,
        m=args.m,
        ef_construction=args.scale_ef_construction,
        ef_search=args.ef_search,
        seed=args.seed,
        run_200k_768=bool(args.run_200k_768),
    )
    report_md = render_report(results)
    out = write_report(results, args.output)
    print(f"Wrote {out}")
    if not args.no_archive:
        run_dir = write_run_archive(
            results,
            report_md,
            root=args.run_root,
            version="v12",
            day="20270102",
        )
        print(f"Archived immutable run to {run_dir}")
    print(
        f"v12 dims={','.join(str(d) for d in dims)} scenarios={','.join(scenarios)} "
        f"N={n_vectors} wall={results['meta']['wall_seconds']:.2f}s"
    )
    for item in results.get("verdict", []):
        print(f"  {item}")
    if args.json_output:
        Path(args.json_output).write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.suite == "v14":
        return _run_v14(args)
    if args.suite == "v12":
        return _run_v12(args)
    if args.suite == "v11":
        return _run_v11(args)
    if args.suite == "v10":
        return _run_v10(args)
    if args.suite == "v9":
        return _run_v9(args)
    if args.suite == "v8":
        return _run_v8(args)
    if args.suite == "v7":
        return _run_v7(args)
    if args.suite == "v6":
        return _run_v6(args)
    if args.suite == "v5":
        return _run_v5(args)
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


def main_v5(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v5", *args]
    return main(args)


def main_v6(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v6", *args]
    return main(args)


def main_v7(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v7", *args]
    return main(args)


def main_v8(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v8", *args]
    return main(args)


def main_v9(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v9", *args]
    return main(args)


def main_v10(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v10", *args]
    return main(args)


def main_v11(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v11", *args]
    return main(args)


def main_v12(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v12", *args]
    return main(args)


def main_v14(argv: list[str] | None = None) -> int:
    args = list(argv) if argv is not None else sys.argv[1:]
    if "--suite" not in args:
        args = ["--suite", "v14", *args]
    return main(args)


if __name__ == "__main__":
    raise SystemExit(main())
