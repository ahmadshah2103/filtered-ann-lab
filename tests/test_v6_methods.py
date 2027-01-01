"""v6 BudgetQuantHNSW, AtlasBudgetQuantHNSW, real-embedding helpers, figures, archive."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from filtered_ann_lab.bench.archive import V6_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.footprint import storage_block_for_methods
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v6 import run_v6_benchmark
from filtered_ann_lab.index.atlas import AnchorAtlas
from filtered_ann_lab.index.budget_quant import (
    make_atlas_budget_quant_method,
    make_budget_quant_method,
)
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.real_embeddings import (
    dataset_from_vectors,
    load_hdf5_subset,
    sha256_file,
)
from filtered_ann_lab.workloads.vectors import _l2_normalize


def test_budget_quant_has_no_sprt_and_no_atlas(small_index):
    method = make_budget_quant_method(
        small_index, ef_search=48, exact_scan_threshold=8, high_selectivity=0.20
    )
    assert method.name == "BudgetQuantHNSW"
    assert method.use_sprt is False
    assert method.atlas is None
    assert method.sidecar is not None
    assert method.use_quant_cutover is True


def test_budget_quant_returns_only_matching_ids(small_dataset, small_index):
    method = make_budget_quant_method(
        small_index, ef_search=48, exact_scan_threshold=8, high_selectivity=0.20
    )
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.25, predicate_type="equality", seed=5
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


def test_budget_quant_respects_hard_work_budget(small_dataset, small_index):
    method = make_budget_quant_method(
        small_index, ef_search=48, exact_scan_threshold=4, high_selectivity=0.20
    )
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.40, predicate_type="range", seed=6
    )
    method.install_predicate_index(wl.index)
    fq = wl.queries[0]
    method.search(fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity)
    if method.last_cutover != "exact_floor":
        budget = method.work_budget(int(fq.matching_ids.size))
        assert method.last_graph_dist_evals <= budget


def test_atlas_budget_quant_keeps_atlas_bytes(small_dataset, small_index):
    atlas = AnchorAtlas(small_dataset.vectors, k=16, seed=3, n_iter=4)
    method = make_atlas_budget_quant_method(
        small_index,
        atlas=atlas,
        ef_search=48,
        exact_scan_threshold=8,
    )
    plain = make_budget_quant_method(small_index, ef_search=48, exact_scan_threshold=8)
    assert method.name == "AtlasBudgetQuantHNSW"
    assert method.atlas is atlas
    assert method.use_sprt is False
    assert method.index_nbytes() == plain.index_nbytes() + atlas.nbytes()
    wl = generate_predicate_workload(
        small_dataset, "positive", 0.20, predicate_type="compound", seed=7
    )
    method.install_predicate_index(wl.index)
    fq = wl.queries[0]
    pred, _, _ = method.search(
        fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
    )
    for i in pred:
        assert fq.matching_mask[int(i)] == 1
    exact = ExactSIMD(small_dataset.vectors)
    truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
    assert truth.size >= 1


def test_storage_footprint_separates_budget_and_atlas(small_dataset, small_index):
    atlas = AnchorAtlas(small_dataset.vectors, k=16, seed=3, n_iter=4)
    budget = make_budget_quant_method(small_index, ef_search=32, exact_scan_threshold=8)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=8
    )
    block = storage_block_for_methods(
        small_index,
        ("ExactSIMD", "BitsetHNSW", "BudgetQuantHNSW", "AtlasBudgetQuantHNSW"),
        predicate_index=wl.index,
        sidecar=budget.sidecar,
        atlas=atlas,
    )
    b = block["by_method"]["BudgetQuantHNSW"]
    a = block["by_method"]["AtlasBudgetQuantHNSW"]
    assert "anchor_atlas" not in b["components"]
    assert "anchor_atlas" in a["components"]
    assert a["raw_bytes"] > b["raw_bytes"]
    assert b["ratio_vs_plain_hnsw_raw"] > 1.0


def test_real_embedding_helpers_are_offline(tmp_path: Path):
    rng = np.random.default_rng(0)
    vectors = _l2_normalize(rng.normal(size=(120, 16)).astype(np.float32))
    queries = _l2_normalize(rng.normal(size=(6, 16)).astype(np.float32))
    ds = dataset_from_vectors(vectors, queries, seed=0, kind="real:fixture")
    assert ds.n == 120
    assert ds.dim == 16
    assert ds.queries.shape == (6, 16)
    path = tmp_path / "tiny.hdf5"
    import h5py

    with h5py.File(path, "w") as fh:
        fh.create_dataset("train", data=vectors)
        fh.create_dataset("test", data=queries)
        fh.attrs["distance"] = "angular"
    loaded_v, loaded_q, info = load_hdf5_subset(path, n_vectors=100, n_queries=5, seed=0)
    assert loaded_v.shape == (100, 16)
    assert loaded_q.shape == (5, 16)
    assert info["unit_normalized"] is True
    digest = sha256_file(path)
    assert len(digest) == 64


def test_v6_archive_and_smoke_metrics(tmp_path: Path):
    results = run_v6_benchmark(
        n_vectors=240,
        dim=16,
        n_queries=4,
        k=10,
        m=8,
        ef_construction=16,
        ef_search=24,
        seed=2,
        selectivities=(0.25,),
        regimes=("uncorrelated",),
        predicate_types=("equality",),
        exact_scan_threshold=8,
        run_real=False,
    )
    assert results["meta"]["version"] == "v6"
    hard = results["hard_intrinsic"]
    cell = hard["cells"]["equality"]["uncorrelated"]["0.25"]
    for method in results["methods"]:
        row = cell[method]
        assert "cpu_p50_ms" in row and "cpu_p99_ms" in row and "cpu_mean_ms" in row
        assert 0.0 <= row["recall"] <= 1.0
    md = render_report(results)
    assert "v6" in md
    assert "BudgetQuantHNSW" in md
    assert "AtlasBudgetQuantHNSW" in md
    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v6", day="20270101"
    )
    assert run_dir.name == "v6_20270101"
    for name in ("results.json", "results.csv", "metadata.json", "report.md"):
        assert (run_dir / name).is_file()
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert payload["meta"]["version"] == "v6"
    meta = json.loads((run_dir / "metadata.json").read_text(encoding="utf-8"))
    for key in (
        "git_sha",
        "version",
        "datasets",
        "hnsw_params",
        "real_embedding",
        "storage",
        "cpu_model",
        "total_wall_time_s",
    ):
        assert key in meta
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V6_CSV_COLUMNS)
        rows = list(reader)
    assert {row["method"] for row in rows} == set(results["methods"])


def test_figure_generator_smoke(tmp_path: Path):
    import importlib.util

    script = Path(__file__).resolve().parents[1] / "scripts" / "generate_figures.py"
    spec = importlib.util.spec_from_file_location("generate_figures", script)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = tmp_path / "figures"
    written = mod.generate_all(
        runs_root=Path(__file__).resolve().parents[1] / "benchmarks" / "runs",
        out_dir=out,
    )
    expected = {
        "pareto_recall_latency.png",
        "pareto_recall_latency.svg",
        "scaling_50k_to_200k.png",
        "scaling_50k_to_200k.svg",
        "trigger_ablation.png",
        "trigger_ablation.svg",
        "storage_ram_breakdown.png",
        "storage_ram_breakdown.svg",
    }
    assert expected.issubset({p.name for p in written})
    for name in expected:
        path = out / name
        assert path.is_file()
        assert path.stat().st_size > 100
