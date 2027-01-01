"""v10 MaskSwitched-IVF bitmask skips, yield probing, kernel switch, and recall."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from filtered_ann_lab.bench.archive import V9_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v10 import run_million_crossover, run_v10_benchmark
from filtered_ann_lab.c_kernels.loader import C99Engine, C99IvfEngine, load_c99_library
from filtered_ann_lab.index.c99_methods import C99ExactSIMD
from filtered_ann_lab.index.mask_switched import (
    KERNEL_SPARSE,
    make_mask_switched,
    make_mask_switched_always_fastscan,
    make_mask_switched_fixed_nprobe,
)
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.vectors import (
    generate_clustered_dataset,
    generate_hard_intrinsic_dataset,
)


def test_ivf_default_k_and_abi():
    lib = load_c99_library()
    assert int(lib.fa_c99_abi_version()) == 11
    assert int(lib.fa_ivf_default_k(50_000)) == 256
    assert int(lib.fa_ivf_default_k(1_000_000)) == 1000


def test_bitmask_popcount_matches_numpy():
    ds = generate_clustered_dataset(n_vectors=512, dim=32, n_queries=2, n_clusters=8, seed=4)
    engine = C99IvfEngine(ds.vectors, k_clusters=16, seed=4, n_iter=3, sample_n=256)
    mask = np.zeros(ds.n, dtype=np.uint8)
    mask[::3] = 1
    offsets = engine.offsets
    reorder = engine.reorder_ids
    for cluster in range(engine.k_clusters):
        begin = int(offsets[cluster])
        end = int(offsets[cluster + 1])
        members = reorder[begin:end]
        expect = int(mask[members].sum()) if members.size else 0
        got = engine.cluster_popcount(mask, cluster)
        assert got == expect
    engine.close()


def test_yield_budget_stops_before_full_probe():
    ds = generate_hard_intrinsic_dataset(n_vectors=800, dim=32, n_queries=4, seed=2)
    engine = C99IvfEngine(ds.vectors, k_clusters=32, seed=2, n_iter=3, sample_n=400)
    ids = np.arange(ds.n, dtype=np.int32)
    query = ds.queries[0]
    _, _, _, small = engine.search(
        query, ids, k=10, rerank_k=32, yield_budget=40, nprobe=engine.k_clusters, theta=0.125
    )
    _, _, _, full = engine.search(
        query, ids, k=10, rerank_k=400, yield_budget=10_000, nprobe=engine.k_clusters, theta=0.125
    )
    assert small["survivors"] >= 40
    assert small["nprobe"] <= full["nprobe"]
    assert small["survivors"] <= full["survivors"]
    engine.close()


def test_sparse_and_dense_kernels_return_same_ids():
    ds = generate_clustered_dataset(n_vectors=640, dim=48, n_queries=2, n_clusters=8, seed=6)
    engine = C99IvfEngine(ds.vectors, k_clusters=16, seed=6, n_iter=3, sample_n=320)
    ids = np.arange(0, ds.n, 2, dtype=np.int32)
    query = ds.queries[0]
    cluster = 0
    out_ids, sparse, dense = engine.score_cluster_kernels(query, ids, cluster)
    assert out_ids.size == sparse.size == dense.size
    if out_ids.size:
        corr = float(np.corrcoef(sparse, dense)[0, 1]) if out_ids.size > 1 else 1.0
        assert corr > 0.95
        switched = make_mask_switched(engine, rerank_k=64, yield_budget=10_000)
        fast = make_mask_switched_always_fastscan(engine, rerank_k=64, yield_budget=10_000)
        sparse_m = make_mask_switched(
            engine, rerank_k=64, yield_budget=10_000, kernel_mode=KERNEL_SPARSE, name="sparse"
        )
        pred_s, _, _ = switched.search(query, ids, k=10)
        pred_f, _, _ = fast.search(query, ids, k=10)
        pred_p, _, _ = sparse_m.search(query, ids, k=10)
        assert set(pred_s.tolist()) <= set(ids.tolist())
        rec_sf = len(set(pred_s.tolist()) & set(pred_f.tolist())) / 10.0
        rec_sp = len(set(pred_s.tolist()) & set(pred_p.tolist())) / 10.0
        assert rec_sf >= 0.7
        assert rec_sp >= 0.7
    engine.close()


def test_mask_switched_recall_and_fixed_nprobe(small_dataset):
    ivf = C99IvfEngine(small_dataset.vectors, k_clusters=16, seed=7, n_iter=4, sample_n=400)
    graph = C99Engine(small_dataset.vectors, m=8, ef_construction=32, seed=7)
    exact = C99ExactSIMD(graph)
    method = make_mask_switched(ivf, rerank_k=64, yield_budget=128)
    fixed = make_mask_switched_fixed_nprobe(ivf, rerank_k=64, nprobe=4)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=11
    )
    fq = wl.queries[0]
    truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
    pred, _, stats = method.search(fq.query, fq.matching_ids, k=10)
    pred_f, _, _ = fixed.search(fq.query, fq.matching_ids, k=10)
    for i in pred:
        assert fq.matching_mask[int(i)] == 1
    rec = recall_at_k(pred, truth, k=10)
    rec_f = recall_at_k(pred_f, truth, k=10)
    assert rec >= 0.7
    assert 0.0 <= rec_f <= 1.0
    assert stats.dist_evals >= 1
    assert method.last_stats["survivors"] >= 1
    ivf.close()
    graph.close()


def test_v10_archive_and_smoke_metrics(tmp_path: Path):
    results = run_v10_benchmark(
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
        yield_budget=64,
    )
    assert results["meta"]["version"] == "v10"
    hard = results["hard_intrinsic"]
    cell = hard["cells"]["equality"]["uncorrelated"]["0.25"]
    for method in results["methods"]:
        row = cell[method]
        assert "cpu_p50_ms" in row and "p95_ms" in row
        assert 0.0 <= row["recall"] <= 1.0
    md = render_report(results)
    assert "v10" in md
    assert "MaskSwitchedIVF" in md
    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v10", day="20270101"
    )
    assert run_dir.name == "v10_20270101"
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert payload["meta"]["version"] == "v10"
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V9_CSV_COLUMNS)
        rows = list(reader)
    assert {row["method"] for row in rows} >= {
        "ExactSIMD",
        "UpfrontSQ4FastScan",
        "BudgetQuantHNSW",
        "MaskSwitchedIVF",
        "MaskSwitchedIVF-FixedNprobe",
        "MaskSwitchedIVF-AlwaysFastScan",
    }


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
        regimes=("uncorrelated", "adversarial"),
        rerank_k=64,
        yield_budget=64,
    )
    assert block["meta"]["hnsw_built"] is True
    cell = block["cells"]["equality"]["uncorrelated"]["0.25"]
    assert "MaskSwitchedIVF" in cell
    engine_build = block["meta"]["ivf_build_wall_s"]
    assert engine_build >= 0.0
