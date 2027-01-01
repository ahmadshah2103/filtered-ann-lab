"""v9 AVX2 vpshufb UpfrontSQ4FastScan, ISA reporting, archive, and offline smoke."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from filtered_ann_lab.bench.archive import V9_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v9 import run_million_crossover, run_v9_benchmark
from filtered_ann_lab.c_kernels.loader import (
    C99Engine,
    compile_c99_library,
    fastscan_uses_avx2,
    isa_report,
    load_c99_library,
)
from filtered_ann_lab.index.c99_methods import (
    C99ExactSIMD,
    C99UpfrontSQ4ExactSIMD,
    C99UpfrontSQ4FastScan,
)
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset


def test_c99_library_reports_abi_and_isa():
    path = compile_c99_library(force=True)
    assert path.is_file()
    lib = load_c99_library()
    assert int(lib.fa_c99_abi_version()) == 11
    report = isa_report()
    assert "isa_flags" in report
    assert "fastscan_uses_avx2" in report
    flags = int(report["isa_flags"])
    names = set(report["isa_flag_names"])
    if flags & 1:
        assert "AVX2" in names
        assert fastscan_uses_avx2() is True
        assert flags & 16
    else:
        assert fastscan_uses_avx2() is False


def test_fastscan_block_matches_scalar_u8_lut():
    ds = generate_clustered_dataset(n_vectors=256, dim=32, n_queries=2, n_clusters=8, seed=9)
    engine = C99Engine(ds.vectors, m=8, ef_construction=16, seed=9, build_graph=False)
    active, scalar = engine.fastscan_block_parity(ds.queries[0], block=1)
    assert active.shape == (32,)
    np.testing.assert_array_equal(active, scalar)
    engine.close()


def test_fastscan_scores_correlate_with_scalar_sq4():
    ds = generate_clustered_dataset(n_vectors=800, dim=64, n_queries=4, n_clusters=8, seed=3)
    engine = C99Engine(ds.vectors, m=8, ef_construction=16, seed=3, build_graph=False)
    ids = np.arange(0, 800, 3, dtype=np.int32)
    query = ds.queries[0]
    scalar = engine.sq4_scalar_scores(query, ids)
    fast = engine.sq4_fastscan_scores(query, ids)
    corr = float(np.corrcoef(scalar, fast)[0, 1])
    assert corr > 0.99
    top_s = set(np.argsort(scalar)[:40].tolist())
    top_f = set(np.argsort(fast)[:40].tolist())
    assert len(top_s & top_f) >= 32
    engine.close()


def test_fastscan_returns_matching_ids_and_recall_sanity(small_dataset):
    engine = C99Engine(small_dataset.vectors, m=8, ef_construction=32, seed=7)
    exact = C99ExactSIMD(engine)
    scalar = C99UpfrontSQ4ExactSIMD(engine, rerank_k=64)
    fast = C99UpfrontSQ4FastScan(engine, rerank_k=64)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=11
    )
    fq = wl.queries[0]
    truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
    pred_s, _, _ = scalar.search(fq.query, fq.matching_ids, k=10)
    pred_f, _, stats = fast.search(fq.query, fq.matching_ids, k=10)
    for i in pred_f:
        assert fq.matching_mask[int(i)] == 1
    rec_f = recall_at_k(pred_f, truth, k=10)
    rec_s = recall_at_k(pred_s, truth, k=10)
    assert 0.0 <= rec_f <= 1.0
    assert rec_f + 1e-9 >= rec_s - 0.2
    assert stats.dist_evals >= 1
    engine.close()


def test_fastscan_sidecar_padding_is_block_aligned():
    ds = generate_clustered_dataset(n_vectors=200, dim=32, n_queries=2, n_clusters=8, seed=5)
    engine = C99Engine(ds.vectors, m=8, ef_construction=16, seed=5, build_graph=False)
    assert engine.n_fs_blocks == 7
    assert engine.sq4_fastscan_nbytes() == 7 * 16 * 32 + 32 * 4 * 2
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
    assert "UpfrontSQ4FastScan" in block["methods"]


def test_v9_archive_and_smoke_metrics(tmp_path: Path):
    results = run_v9_benchmark(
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
    assert results["meta"]["version"] == "v9"
    hard = results["hard_intrinsic"]
    cell = hard["cells"]["equality"]["uncorrelated"]["0.25"]
    for method in results["methods"]:
        row = cell[method]
        assert "cpu_p50_ms" in row and "cpu_p99_ms" in row and "cpu_mean_ms" in row
        assert 0.0 <= row["recall"] <= 1.0
    md = render_report(results)
    assert "v9" in md
    assert "UpfrontSQ4FastScan" in md
    assert "BudgetQuantHNSW" in md
    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v9", day="20270101"
    )
    assert run_dir.name == "v9_20270101"
    for name in ("results.json", "results.csv", "metadata.json", "report.md"):
        assert (run_dir / name).is_file()
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert payload["meta"]["version"] == "v9"
    meta = json.loads((run_dir / "metadata.json").read_text(encoding="utf-8"))
    for key in (
        "git_sha",
        "version",
        "scaling",
        "hnsw_params",
        "real_embedding",
        "storage",
        "cpu_model",
        "cpu_simd",
        "isa",
        "c99_compile_flags",
        "total_wall_time_s",
        "million_crossover",
    ):
        assert key in meta
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V9_CSV_COLUMNS)
        rows = list(reader)
    assert {row["method"] for row in rows} >= {
        "ExactSIMD",
        "UpfrontQuantExactSIMD",
        "UpfrontSQ4ExactSIMD",
        "UpfrontSQ4FastScan",
        "BudgetQuantHNSW",
    }
