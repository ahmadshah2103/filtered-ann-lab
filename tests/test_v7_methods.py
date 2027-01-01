"""v7 UpfrontQuantExactSIMD, QuantGraphBudgetHNSW, archive, and offline probe helpers."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from filtered_ann_lab.bench.archive import V7_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.footprint import storage_block_for_methods
from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v7 import run_million_probe, run_v7_benchmark
from filtered_ann_lab.index.budget_quant import make_budget_quant_method
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.quant_graph import make_quant_graph_method
from filtered_ann_lab.index.upfront_quant import make_upfront_quant_method
from filtered_ann_lab.workloads.filters import generate_predicate_workload


def test_upfront_quant_returns_only_matching_ids(small_dataset):
    method = make_upfront_quant_method(small_dataset.vectors, rerank_k=64)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=11
    )
    fq = wl.queries[0]
    pred, _, stats = method.search(fq.query, fq.matching_ids, k=10)
    for i in pred:
        assert fq.matching_mask[int(i)] == 1
    assert stats.dist_evals >= 1
    exact = ExactSIMD(small_dataset.vectors)
    truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
    rec = recall_at_k(pred, truth, k=10)
    assert rec >= 0.5


def test_upfront_quant_tiny_match_set_is_exact(small_dataset):
    method = make_upfront_quant_method(small_dataset.vectors, rerank_k=4000, exact_below=64)
    n = small_dataset.vectors.shape[0]
    matching_ids = np.arange(min(20, n), dtype=np.int32)
    query = small_dataset.queries[0]
    pred, _, _ = method.search(query, matching_ids, k=10)
    exact = ExactSIMD(small_dataset.vectors)
    truth, _, _ = exact.search(query, matching_ids, k=10)
    assert recall_at_k(pred, truth, k=10) == 1.0
    assert method.last_used_exact is True


def test_quant_graph_has_sidecar_and_no_extra_atlas(small_index):
    method = make_quant_graph_method(
        small_index, ef_search=48, exact_scan_threshold=8, high_selectivity=0.20
    )
    budget = make_budget_quant_method(small_index, ef_search=48, exact_scan_threshold=8)
    assert method.name == "QuantGraphBudgetHNSW"
    assert method.sidecar is not None
    assert method.sidecar.nbytes() == budget.sidecar.nbytes()
    assert method.index_nbytes() >= method.index.graph_nbytes() + method.sidecar.nbytes()


def test_quant_graph_returns_only_matching_ids(small_dataset, small_index):
    method = make_quant_graph_method(
        small_index, ef_search=48, exact_scan_threshold=8, high_selectivity=0.20
    )
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.25, predicate_type="equality", seed=12
    )
    method.install_predicate_index(wl.index)
    fq = wl.queries[0]
    pred, _, stats = method.search(
        fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
    )
    for i in pred:
        assert fq.matching_mask[int(i)] == 1
    assert stats.sprt_abort is False
    assert method.last_cutover in ("exact_floor", "budget_cutover", "graph_completed")


def test_quant_graph_respects_hard_work_budget(small_dataset, small_index):
    method = make_quant_graph_method(
        small_index, ef_search=48, exact_scan_threshold=4, high_selectivity=0.20
    )
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.40, predicate_type="range", seed=13
    )
    method.install_predicate_index(wl.index)
    fq = wl.queries[0]
    method.search(fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity)
    if method.last_cutover != "exact_floor":
        budget = method.work_budget(int(fq.matching_ids.size))
        assert method.last_graph_dist_evals <= budget


def test_storage_footprint_upfront_has_no_graph(small_dataset, small_index):
    budget = make_budget_quant_method(small_index, ef_search=32, exact_scan_threshold=8)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=14
    )
    block = storage_block_for_methods(
        small_index,
        ("ExactSIMD", "UpfrontQuantExactSIMD", "BudgetQuantHNSW", "QuantGraphBudgetHNSW"),
        predicate_index=wl.index,
        sidecar=budget.sidecar,
        atlas=None,
    )
    up = block["by_method"]["UpfrontQuantExactSIMD"]
    qg = block["by_method"]["QuantGraphBudgetHNSW"]
    bq = block["by_method"]["BudgetQuantHNSW"]
    assert "hnsw_graph" not in up["components"]
    assert "quant_1bit_sidecar" in up["components"]
    assert "hnsw_graph" in qg["components"]
    assert qg["raw_bytes"] == bq["raw_bytes"]
    assert up["raw_bytes"] < qg["raw_bytes"]


def test_million_probe_helper_is_offline_and_tiny():
    probe = run_million_probe(
        n_vectors=400,
        dim=16,
        n_queries=4,
        k=10,
        seed=1,
        selectivities=(0.25,),
        rerank_k=64,
    )
    assert probe["meta"]["hnsw_built"] is False
    cell = probe["cells"]["0.25"]
    assert 0.0 <= cell["UpfrontQuantExactSIMD"]["recall"] <= 1.0
    assert "cpu_p50_ms" in cell["UpfrontQuantExactSIMD"]
    assert "4000" in cell["rerank_sweep"] or "64" in str(cell["rerank_sweep"])


def test_v7_archive_and_smoke_metrics(tmp_path: Path):
    results = run_v7_benchmark(
        n_vectors=240,
        dim=16,
        n_queries=4,
        scale_queries=3,
        k=10,
        m=8,
        ef_construction=16,
        scale_ef_construction=16,
        ef_search=24,
        seed=2,
        scale_ns=(240,),
        selectivities=(0.25,),
        regimes=("uncorrelated",),
        predicate_types=("equality",),
        exact_scan_threshold=8,
        run_real=False,
        run_probe=True,
        probe_n=300,
        probe_queries=3,
        rerank_k=64,
    )
    assert results["meta"]["version"] == "v7"
    hard = results["hard_intrinsic"]
    cell = hard["cells"]["equality"]["uncorrelated"]["0.25"]
    for method in results["methods"]:
        row = cell[method]
        assert "cpu_p50_ms" in row and "cpu_p99_ms" in row and "cpu_mean_ms" in row
        assert 0.0 <= row["recall"] <= 1.0
    md = render_report(results)
    assert "v7" in md
    assert "UpfrontQuantExactSIMD" in md
    assert "QuantGraphBudgetHNSW" in md
    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v7", day="20270101"
    )
    assert run_dir.name == "v7_20270101"
    for name in ("results.json", "results.csv", "metadata.json", "report.md"):
        assert (run_dir / name).is_file()
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert payload["meta"]["version"] == "v7"
    meta = json.loads((run_dir / "metadata.json").read_text(encoding="utf-8"))
    for key in (
        "git_sha",
        "version",
        "scaling",
        "hnsw_params",
        "real_embedding",
        "storage",
        "cpu_model",
        "total_wall_time_s",
        "million_probe",
    ):
        assert key in meta
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V7_CSV_COLUMNS)
        rows = list(reader)
    assert {row["method"] for row in rows} >= {"ExactSIMD", "UpfrontQuantExactSIMD"}
