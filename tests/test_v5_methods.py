"""v5 trigger policies, trap generator, metrics, and archive exporter."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from filtered_ann_lab.bench.archive import V5_CSV_COLUMNS, write_run_archive
from filtered_ann_lab.bench.footprint import (
    measure_component_storage,
    storage_block_for_methods,
    time_call_cpu,
)
from filtered_ann_lab.bench.report import render_report
from filtered_ann_lab.bench.v5 import run_v5_benchmark
from filtered_ann_lab.index.atlas import AnchorAtlas
from filtered_ann_lab.index.atlas_hnsw import make_atlas_policy
from filtered_ann_lab.index.quant import QuantizedSidecar
from filtered_ann_lab.index.triggers import (
    TRIGGER_POLICIES,
    BudgetOnlyDetector,
    NaiveWindow,
    UpfrontOnlyDetector,
    make_detector,
)
from filtered_ann_lab.workloads.filters import (
    default_trap_local_k,
    generate_extreme_trap_workload,
    generate_predicate_workload,
    local_match_rate,
    nearest_query_ids,
)
from filtered_ann_lab.workloads.predicates import PredicateIndex
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset


def test_four_trigger_policies_are_registered():
    assert TRIGGER_POLICIES == ("WaldSPRT", "NaiveWindow", "BudgetOnly", "UpfrontOnly")
    for policy in TRIGGER_POLICIES:
        det = make_detector(policy, selectivity=0.25)
        decision = det.run([False] * 40)
        if policy in ("WaldSPRT", "NaiveWindow"):
            assert decision == "collapse"
        else:
            assert decision == "continue"


def test_naive_window_fires_when_last_w_pass_rate_below_five_percent():
    det = NaiveWindow(window=30, threshold=0.05)
    # 30 failures: rate 0% < 5%.
    assert det.run([False] * 30) == "collapse"
    healthy = NaiveWindow(window=30, threshold=0.05)
    # 25% pass rate stays above 5%.
    obs = [i % 4 == 0 for i in range(60)]
    assert healthy.run(obs) != "collapse"


def test_budget_and_upfront_detectors_never_collapse():
    assert BudgetOnlyDetector().run([False] * 100) == "continue"
    assert UpfrontOnlyDetector().run([False] * 100) == "continue"


def test_atlas_policies_track_cutover_and_time_to_detect(small_dataset, small_index):
    trap = generate_extreme_trap_workload(small_dataset, 0.25, seed=11)
    healthy = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.45, predicate_type="equality", seed=12
    )
    for policy in TRIGGER_POLICIES:
        method = make_atlas_policy(
            small_index,
            policy,
            ef_search=48,
            exact_scan_threshold=8,
            high_selectivity=0.20,
            atlas_k=16,
        )
        fq = trap.queries[0]
        pindex = trap.query_indexes[0]
        method.install_predicate_index(pindex)
        pred, _, _ = method.search(
            fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
        )
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        if policy == "UpfrontOnly":
            assert method.last_midsearch_cutover is False
            assert method.last_atlas_triggered is False
        if policy in ("WaldSPRT", "NaiveWindow") and method.last_trigger_fired:
            assert method.last_trigger_hops >= 0
            assert method.last_trigger_dist_evals >= 0

        hq = healthy.queries[0]
        method.install_predicate_index(healthy.index)
        method.search(hq.query, k=10, predicate=hq.predicate, selectivity_hint=hq.selectivity)
        # Metric fields exist on every policy after a healthy query as well.
        assert hasattr(method, "last_midsearch_cutover")
        assert hasattr(method, "last_trigger_hops")
        assert hasattr(method, "last_trigger_dist_evals")


def test_extreme_trap_local_match_rate_below_one_percent():
    ds = generate_hard_intrinsic_dataset(n_vectors=2000, dim=32, n_queries=8, seed=4)
    for sel in (0.15, 0.25):
        wl = generate_extreme_trap_workload(ds, sel, seed=9)
        local_k = default_trap_local_k(ds.n)
        assert local_k >= 200 or ds.n < 200
        for fq in wl.queries:
            assert 0.12 <= fq.selectivity <= 0.28
            near = nearest_query_ids(ds, fq.query, local_k)
            rate = local_match_rate(fq.matching_mask, near)
            assert rate < 0.01


def test_cpu_timing_and_ondisk_storage_accounting(small_dataset, small_index):
    def _work():
        acc = 0.0
        for i in range(2000):
            acc += float(i) * 0.5
        return acc

    value, wall_s, cpu_s = time_call_cpu(_work)
    assert value > 0.0
    assert wall_s >= 0.0
    assert cpu_s >= 0.0

    atlas = AnchorAtlas(small_dataset.vectors, k=16, seed=3, n_iter=4)
    sidecar = QuantizedSidecar(small_dataset.vectors, kind="binary", rerank_k=32)
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=8
    )
    components = measure_component_storage(
        small_index,
        predicate_index=wl.index,
        sidecar=sidecar,
        atlas=atlas,
    )
    for name in (
        "hnsw_graph",
        "fp32_vectors",
        "roaring_predicate_index",
        "quant_1bit_sidecar",
        "anchor_atlas",
        "ivf_lists",
    ):
        assert name in components
        assert components[name]["raw_bytes"] >= 0
        assert components[name]["compressed_bytes"] >= 0
    assert components["hnsw_graph"]["raw_bytes"] > 0
    assert components["fp32_vectors"]["raw_bytes"] > 0
    assert components["roaring_predicate_index"]["raw_bytes"] > 0
    assert components["quant_1bit_sidecar"]["raw_bytes"] > 0
    assert components["anchor_atlas"]["raw_bytes"] > 0
    assert components["ivf_lists"]["raw_bytes"] == 0
    # Compressed graph+vectors should not exceed a loose multiple of raw serialized size.
    assert components["fp32_vectors"]["compressed_bytes"] <= components["fp32_vectors"]["raw_bytes"] * 2

    block = storage_block_for_methods(
        small_index,
        ("ExactSIMD", "BitsetHNSW", "AtlasAdaptiveHNSW+QuantCutover", "UpfrontOnly"),
        predicate_index=wl.index,
        sidecar=sidecar,
        atlas=atlas,
    )
    atlas_disk = block["by_method"]["AtlasAdaptiveHNSW+QuantCutover"]
    exact_disk = block["by_method"]["ExactSIMD"]
    assert atlas_disk["raw_bytes"] > exact_disk["raw_bytes"]
    assert atlas_disk["ratio_vs_plain_hnsw_raw"] > 1.0
    assert exact_disk["ratio_vs_fp32_raw"] >= 1.0
    assert isinstance(wl.index, PredicateIndex)


def test_v5_archive_exporter_and_smoke_metrics(tmp_path: Path):
    results = run_v5_benchmark(
        ablation_n=400,
        ablation_q=4,
        scale_q=3,
        dim=16,
        seed=1,
        scale_ns=(300, 360),
        ablation_ef_construction=16,
        scale_ef_construction=16,
        ef_search=24,
        m=8,
        k=10,
        ablation_cells=(
            ("extreme_trap", "trap", 0.25),
            ("uncorrelated", "false_alarm", 0.25),
        ),
        scale_selectivities=(0.25,),
        scale_regimes=("uncorrelated",),
    )
    assert results["meta"]["version"] == "v5"
    trap = results["trigger_ablation"]["trap_checks"]["0.25"]
    assert trap["max_local_match_rate"] < 0.01
    cell = results["trigger_ablation"]["cells"]["uncorrelated|false_alarm|0.25"]
    for policy in TRIGGER_POLICIES:
        row = cell["policies"][policy]
        assert "false_positive_cutover_rate" in row
        assert "mean_time_to_detect_hops" in row
        assert "mean_time_to_detect_evals" in row
        assert "cpu_p50_ms" in row and "cpu_p99_ms" in row and "cpu_mean_ms" in row
        assert 0.0 <= row["false_positive_cutover_rate"] <= 1.0
    assert "storage" in results["trigger_ablation"]
    assert results["trigger_ablation"]["meta"]["build_cpu_s"] >= 0.0
    md = render_report(results)
    assert "Honest verdict" in md
    assert "WaldSPRT" in md
    assert "NaiveWindow" in md
    assert "Scaling curve" in md
    assert "Storage & CPU Footprint" in md

    run_dir = write_run_archive(
        results, md, root=tmp_path / "runs", version="v5", day="20270101"
    )
    assert run_dir.name == "v5_20270101"
    for name in ("results.json", "results.csv", "metadata.json", "report.md"):
        assert (run_dir / name).is_file()
    payload = json.loads((run_dir / "results.json").read_text(encoding="utf-8"))
    assert "trigger_ablation" in payload and "scaling_curve" in payload
    meta = json.loads((run_dir / "metadata.json").read_text(encoding="utf-8"))
    for key in (
        "git_sha",
        "version",
        "ablation",
        "scaling",
        "hnsw_params",
        "cpu_model",
        "ram_total_bytes",
        "python_version",
        "numpy_version",
        "pyroaring_version",
        "build_time_s",
        "build_cpu_s",
        "total_wall_time_s",
        "storage",
    ):
        assert key in meta
    assert meta["version"] == "v5"
    with (run_dir / "results.csv").open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == list(V5_CSV_COLUMNS)
        rows = list(reader)
    experiments = {row["experiment"] for row in rows}
    assert experiments == {"trigger_ablation", "scaling_curve"}
