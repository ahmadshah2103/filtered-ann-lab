"""Smoke-run the benchmark runner and Markdown report generator."""

from __future__ import annotations

from pathlib import Path

from filtered_ann_lab.bench.cli import main
from filtered_ann_lab.bench.report import render_report, write_report
from filtered_ann_lab.bench.runner import run_benchmark


def test_benchmark_runner_and_report(tmp_path: Path):
    results = run_benchmark(
        n_vectors=400,
        dim=16,
        n_queries=6,
        k=10,
        m=8,
        ef_construction=24,
        ef_search=32,
        seed=1,
        selectivities=(0.05, 0.25),
        regimes=("uncorrelated", "adversarial"),
        predicate_types=("equality", "range"),
        datasets=("clustered", "hard_intrinsic"),
    )
    assert "clustered" in results["datasets"]
    assert "hard_intrinsic" in results["datasets"]
    cell = results["datasets"]["clustered"]["cells"]["equality"]["adversarial"]["0.05"]["ExactSIMD"]
    assert cell["recall"] == 1.0
    md = render_report(results)
    assert "Recall@10" in md
    assert "CostBoundedAdaptiveHNSW" in md
    assert "CostBoundedAdaptiveHNSW+Teleport+QuantCutover" in md
    assert "AtlasAdaptiveHNSW+QuantCutover" in md
    assert "BitmapPrunedIVF-RaBitQ" in md
    assert "SOAR-BitmapIVF-RaBitQ" in md
    assert "RACORN1" in md
    assert "hard_intrinsic" in md
    assert "equality" in md
    assert "Pareto summary" in md
    out = write_report(results, tmp_path / "report.md")
    assert out.exists()
    text = out.read_text(encoding="utf-8")
    assert "Plain HNSW graph" in text


def test_cli_writes_report(tmp_path: Path):
    out = tmp_path / "cli_report.md"
    rc = main(
        [
            "--n-vectors",
            "300",
            "--dim",
            "16",
            "--queries",
            "4",
            "--m",
            "8",
            "--ef-construction",
            "16",
            "--ef-search",
            "24",
            "--predicate-types",
            "equality",
            "--datasets",
            "clustered",
            "--output",
            str(out),
            "--run-root",
            str(tmp_path / "runs"),
        ]
    )
    assert rc == 0
    assert out.exists()
    assert "Filtered ANN Lab" in out.read_text(encoding="utf-8")
    archives = list((tmp_path / "runs").glob("v4_*"))
    assert archives
    assert (archives[0] / "results.csv").exists()
