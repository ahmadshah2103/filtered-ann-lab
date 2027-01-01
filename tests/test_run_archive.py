"""Immutable benchmark run-archive exporter."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from filtered_ann_lab.bench.archive import CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.runner import run_benchmark


def test_run_archive_writes_four_files_with_schema(tmp_path: Path):
    results = run_benchmark(
        n_vectors=240,
        dim=16,
        n_queries=4,
        k=10,
        m=8,
        ef_construction=16,
        ef_search=24,
        seed=2,
        selectivities=(0.10,),
        regimes=("uncorrelated",),
        predicate_types=("equality",),
        datasets=("clustered",),
    )
    report_md = render_report(results)
    run_dir = write_run_archive(
        results, report_md, root=tmp_path / "runs", version="v4", day="20270101"
    )
    assert run_dir.name == "v4_20270101"
    for name in ("results.json", "results.csv", "metadata.json", "report.md"):
        assert (run_dir / name).is_file()

    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert "datasets" in payload
    meta = json.loads((run_dir / "metadata.json").read_text(encoding="utf-8"))
    for key in (
        "git_sha",
        "version",
        "timestamp_utc",
        "datasets",
        "random_seed",
        "hnsw_params",
        "cpu_model",
        "ram_total_bytes",
        "python_version",
        "numpy_version",
        "pyroaring_version",
        "build_time_s",
        "total_wall_time_s",
    ):
        assert key in meta
    assert meta["version"] == "v4"
    assert isinstance(meta["datasets"], list)

    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(CSV_COLUMNS)
        rows = list(reader)
    assert rows
    assert rows[0]["dataset"] == "clustered"
    assert rows[0]["method"]
    float(rows[0]["recall_at_10"])
    float(rows[0]["p95_ms"])

    text = (run_dir / "report.md").read_text(encoding="utf-8")
    assert "Pareto summary" in text

    # A second archive on the same day must not overwrite the first.
    run_dir2 = write_run_archive(
        results, report_md, root=tmp_path / "runs", version="v4", day="20270101"
    )
    assert run_dir2 != run_dir
    assert (run_dir / "results.json").is_file()
    assert (run_dir2 / "results.json").is_file()
