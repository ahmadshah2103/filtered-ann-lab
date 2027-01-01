"""v8 compiled C99 kernels, SQ4, BudgetQuantHNSW, archive, and offline smoke."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from filtered_ann_lab.bench.archive import V8_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v8 import run_million_crossover, run_v8_benchmark
from filtered_ann_lab.c_kernels.loader import C99Engine, compile_c99_library, load_c99_library
from filtered_ann_lab.index.c99_methods import (
    C99BitsetHNSW,
    C99ExactSIMD,
    C99UpfrontQuantExactSIMD,
    C99UpfrontSQ4ExactSIMD,
    make_c99_budget_quant,
    make_c99_budget_sq4,
)
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset


def test_c99_library_compiles_and_reports_abi():
    path = compile_c99_library(force=True)
    assert path.is_file()
    lib = load_c99_library()
    assert int(lib.fa_c99_abi_version()) == 8


def test_c99_exact_matches_bruteforce():
    ds = generate_clustered_dataset(n_vectors=400, dim=32, n_queries=4, n_clusters=8, seed=4)
    engine = C99Engine(ds.vectors, m=8, ef_construction=32, seed=4)
    exact = C99ExactSIMD(engine)
    ids = np.arange(0, 400, 2, dtype=np.int32)
    query = ds.queries[0]
    pred, dist, stats = exact.search(query, ids, k=10)
    subset = ds.vectors[ids]
    diff = subset - query
    brute = np.einsum("ij,ij->i", diff, diff)
    order = np.argsort(brute, kind="mergesort")[:10]
    assert recall_at_k(pred, ids[order], k=10) == 1.0
    assert stats.dist_evals == ids.size
    assert dist.shape[0] == 10
    engine.close()


def test_upfront_quant_and_sq4_return_matching_ids(small_dataset):
    engine = C99Engine(small_dataset.vectors, m=8, ef_construction=32, seed=7)
    up = C99UpfrontQuantExactSIMD(engine, rerank_k=64)
    sq = C99UpfrontSQ4ExactSIMD(engine, rerank_k=64)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=11
    )
    fq = wl.queries[0]
    exact = C99ExactSIMD(engine)
    truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
    for method in (up, sq):
        pred, _, stats = method.search(fq.query, fq.matching_ids, k=10)
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        assert stats.dist_evals >= 1
        assert 0.0 <= recall_at_k(pred, truth, k=10) <= 1.0
    engine.close()


def test_budget_quant_and_sq4_respect_budget_and_filter(small_dataset):
    engine = C99Engine(small_dataset.vectors, m=8, ef_construction=32, seed=7)
    methods = (
        make_c99_budget_quant(
            engine, ef_search=32, exact_scan_threshold=8, rerank_k=64, calibrate_budget=True
        ),
        make_c99_budget_sq4(
            engine, ef_search=32, exact_scan_threshold=8, rerank_k=64, calibrate_budget=False
        ),
    )
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.25, predicate_type="equality", seed=12
    )
    fq = wl.queries[0]
    for method in methods:
        method.install_predicate_index(wl.index)
        pred, _, stats = method.search(
            fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
        )
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        assert method.last_cutover in ("exact_floor", "budget_cutover", "graph_completed")
        if method.last_cutover != "exact_floor":
            budget = method.work_budget(int(fq.matching_ids.size))
            assert method.last_graph_dist_evals <= budget
        assert stats.dist_evals >= 1
    engine.close()


def test_bitset_hnsw_returns_only_matching_ids(small_dataset):
    engine = C99Engine(small_dataset.vectors, m=8, ef_construction=32, seed=7)
    method = C99BitsetHNSW(engine, ef_search=32)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.40, predicate_type="range", seed=13
    )
    fq = wl.queries[0]
    pred, _, stats = method.search(fq.query, fq.matching_mask, k=10)
    for i in pred:
        assert fq.matching_mask[int(i)] == 1
    assert stats.dist_evals >= 1
    engine.close()


def test_sq4_sidecar_is_half_dimension_bytes():
    ds = generate_clustered_dataset(n_vectors=200, dim=32, n_queries=2, n_clusters=8, seed=5)
    engine = C99Engine(ds.vectors, m=8, ef_construction=16, seed=5, build_graph=False)
    assert engine.sq4.shape == (200, 16)
    assert engine.sq4_nbytes() == 200 * 16 + 32 * 4 * 2
    engine.close()


def test_million_crossover_helper_is_offline_and_tiny():
    block = run_million_crossover(
        n_vectors=300,
        dim=16,
        n_queries=3,
        k=10,
        m=8,
        ef_construction=16,
        ef_search=24,
        seed=1,
        selectivities=(0.25,),
        regimes=("uncorrelated",),
        rerank_k=64,
    )
    assert block["meta"]["hnsw_built"] is True
    cell = block["cells"]["equality"]["uncorrelated"]["0.25"]
    for method in block["methods"]:
        assert 0.0 <= cell[method]["recall"] <= 1.0
        assert "cpu_p50_ms" in cell[method]


def test_v8_archive_and_smoke_metrics(tmp_path: Path):
    results = run_v8_benchmark(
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
        run_million=True,
        million_n=280,
        million_dim=16,
        million_queries=3,
        million_ef_construction=16,
        rerank_k=64,
    )
    assert results["meta"]["version"] == "v8"
    hard = results["hard_intrinsic"]
    cell = hard["cells"]["equality"]["uncorrelated"]["0.25"]
    for method in results["methods"]:
        row = cell[method]
        assert "cpu_p50_ms" in row and "cpu_p99_ms" in row and "cpu_mean_ms" in row
        assert 0.0 <= row["recall"] <= 1.0
    md = render_report(results)
    assert "v8" in md
    assert "UpfrontSQ4ExactSIMD" in md
    assert "BudgetQuantHNSW" in md
    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v8", day="20270101"
    )
    assert run_dir.name == "v8_20270101"
    for name in ("results.json", "results.csv", "metadata.json", "report.md"):
        assert (run_dir / name).is_file()
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert payload["meta"]["version"] == "v8"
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
        "million_crossover",
    ):
        assert key in meta
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V8_CSV_COLUMNS)
        rows = list(reader)
    assert {row["method"] for row in rows} >= {
        "ExactSIMD",
        "UpfrontQuantExactSIMD",
        "UpfrontSQ4ExactSIMD",
        "BudgetQuantHNSW",
    }
