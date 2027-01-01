"""v11 packed-SQ4 MaskSwitched-IVF disk trim and Pareto sweep smoke."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from filtered_ann_lab.bench.archive import V11_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v10 import _IvfSidecarView, _storage_block
from filtered_ann_lab.bench.v11 import run_v11_benchmark
from filtered_ann_lab.c_kernels.loader import C99Engine, C99IvfEngine, load_c99_library
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset


def test_abi_is_v11_and_sparse_unpacks_from_fastscan():
    lib = load_c99_library()
    assert int(lib.fa_c99_abi_version()) == 11
    ds = generate_hard_intrinsic_dataset(n_vectors=640, dim=48, n_queries=2, seed=6)
    engine = C99IvfEngine(ds.vectors, k_clusters=16, seed=6, n_iter=3, sample_n=320)
    ids = np.arange(0, ds.n, 2, dtype=np.int32)
    out_ids, sparse, dense = engine.score_cluster_kernels(ds.queries[0], ids, 0)
    assert out_ids.size == sparse.size == dense.size
    if out_ids.size > 1:
        corr = float(np.corrcoef(sparse, dense)[0, 1])
        assert corr > 0.95
    engine.close()


def test_mask_switched_disk_drops_duplicate_sq4():
    ds = generate_hard_intrinsic_dataset(n_vectors=4000, dim=128, n_queries=2, seed=1)
    ivf = C99IvfEngine(ds.vectors, seed=1)
    graph = C99Engine(ds.vectors, m=8, ef_construction=16, seed=1, build_graph=False)
    wl = generate_predicate_workload(ds, "uncorrelated", 0.10, predicate_type="equality", seed=1)
    storage = _storage_block(graph, ivf, ("MaskSwitchedIVF",), wl.index)
    side = _IvfSidecarView(ivf)
    # Compact SQ4 is N * stride; padded FastScan would be larger.
    assert ivf.sq4.nbytes == ds.n * ((ds.dim + 1) // 2)
    assert side.nbytes() < ivf.sq4.nbytes + ivf.sq4_fs.nbytes
    ratio = storage["by_method"]["MaskSwitchedIVF"]["ratio_vs_fp32_raw"]
    assert ratio < 1.29
    ivf.close()
    graph.close()


def test_v11_archive_and_smoke_metrics(tmp_path: Path):
    results = run_v11_benchmark(
        n_vectors=240,
        n_vectors_2048=240,
        dims=(16,),
        ks=(1, 10),
        k_default=10,
        k_sweep_dim=16,
        n_queries=3,
        m=8,
        ef_construction=16,
        ef_search=24,
        seed=2,
        selectivities=(0.25,),
        regimes=("uncorrelated",),
        recall_tiers=(0.90, 0.99),
        run_200k_768=False,
    )
    assert results["meta"]["version"] == "v11"
    dmat = results["matrices"]["d_recall"]["cells"]["16"]
    assert dmat["k"] == 10
    assert "0.90" in dmat["tiers"] and "0.99" in dmat["tiers"]
    kmat = results["matrices"]["k_recall"]["cells"]
    assert "1" in kmat and "10" in kmat
    md = render_report(results)
    assert "v11" in md
    assert "Dimension × Recall" in md
    assert "k × Recall" in md
    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v11", day="20270102"
    )
    assert run_dir.name == "v11_20270102"
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert payload["meta"]["version"] == "v11"
    assert (run_dir / "d_recall_matrix.json").is_file()
    assert (run_dir / "k_recall_matrix.json").is_file()
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V11_CSV_COLUMNS)
        rows = list(reader)
    assert {row["method"] for row in rows} >= {
        "ExactSIMD",
        "UpfrontQuantExactSIMD",
        "UpfrontSQ4FastScan",
        "MaskSwitchedIVF",
        "BudgetQuantHNSW",
    }
