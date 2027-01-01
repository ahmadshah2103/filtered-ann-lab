"""v3 mechanisms: teleportation, calibrated residual cutover, quantized sidecar, hard dataset."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.index.cost_bounded import (
    CostBoundedAdaptiveHNSW,
    make_quant_method,
    make_teleport_method,
    stride_sample_ids,
)
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.index.quant import QuantizedSidecar
from filtered_ann_lab.workloads.filters import generate_predicate_workload
from filtered_ann_lab.workloads.vectors import generate_hard_intrinsic_dataset


def test_stride_sample_spans_matching_set():
    ids = np.arange(0, 1000, 2, dtype=np.int32)
    sample = stride_sample_ids(ids, 48)
    assert 32 <= sample.size <= 64
    assert sample.min() >= ids.min()
    assert sample.max() <= ids.max()
    assert np.unique(sample).size == sample.size
    # Stride sampling should cover both ends of A, not a single prefix.
    assert sample.max() - sample.min() > 0.5 * (ids.max() - ids.min())


def test_teleport_seeds_layer0_and_returns_matching_ids(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.10, predicate_type="equality", seed=21
    )
    method = make_teleport_method(
        small_index, ef_search=48, exact_scan_threshold=16, teleport_b=32, teleport_m=8
    )
    method.install_predicate_index(wl.index)
    fq = next(q for q in wl.queries if q.matching_ids.size > 16)
    seeds = method._teleport_seeds(fq.query, fq.matching_ids)
    assert 1 <= seeds.size <= 8
    for sid in seeds:
        assert fq.matching_mask[int(sid)] == 1
    pred, _, stats = method.search(
        fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
    )
    assert stats.dist_evals > 0
    for i in pred:
        assert fq.matching_mask[int(i)] == 1


def test_hardware_calibration_and_residual_dedup(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.35, predicate_type="range", seed=22
    )
    method = make_teleport_method(
        small_index,
        ef_search=48,
        exact_scan_threshold=8,
        high_selectivity=0.20,
    )
    assert method.r_hw >= 0.25
    assert 0.08 <= method.alpha_lat <= 0.50
    assert method.calibration_seconds < 1.0
    method.install_predicate_index(wl.index)
    saw_cutover = False
    for fq in wl.queries:
        if fq.matching_ids.size <= 8:
            continue
        pred, _, _ = method.search(
            fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
        )
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        if method.last_cutover in ("sprt_cutover", "budget_cutover"):
            saw_cutover = True
            visited, gen = small_index.visit_state()
            residual = method.last_residual_ids
            if residual.size:
                assert np.all(visited[residual] != gen)
            assert method.last_rescored_visited == 0
        elif method.use_teleport and method.last_residual_ids.size:
            visited, gen = small_index.visit_state()
            assert np.all(visited[method.last_residual_ids] != gen)
            assert method.last_rescored_visited == 0
            # Residual IDs are a subset of A and exclude visited matching nodes.
            assert set(residual.tolist()).issubset(set(fq.matching_ids.tolist()))
    assert saw_cutover or method.last_cutover == "exact_floor"


def test_quantized_sidecar_recall_and_ram(small_dataset, small_index):
    sidecar = QuantizedSidecar(small_dataset.vectors, kind="binary", rerank_k=160)
    exact = ExactSIMD(small_dataset.vectors)
    ids = np.arange(small_dataset.n, dtype=np.int32)
    recalls = []
    for q in small_dataset.queries:
        truth, _, _ = exact.search(q, ids, k=10)
        pred, _, stats = sidecar.search(q, ids, k=10)
        recalls.append(recall_at_k(pred, truth, 10))
        assert stats.dist_evals >= min(10, ids.size)
    # Small fixture: binary + rerank should recover most neighbors.
    assert float(np.mean(recalls)) >= 0.65
    n_words = (small_dataset.dim + 63) // 64
    assert sidecar.nbytes() == small_dataset.n * n_words * 8

    method = make_quant_method(
        small_index, ef_search=48, exact_scan_threshold=16, sidecar_kind="binary", rerank_k=80
    )
    # Graph-only ratio on the tiny fixture is dominated by the sidecar; just
    # check accounting is positive and includes the packed codes.
    assert method.sidecar is not None
    assert method.index_nbytes() > small_index.graph_nbytes()
    assert method.sidecar.nbytes() == sidecar.nbytes()


def test_hard_intrinsic_unfiltered_recall_in_band():
    ds = generate_hard_intrinsic_dataset(n_vectors=50_000, dim=384, n_queries=20, seed=0)
    index = HNSWIndex(ds.vectors, m=16, ef_construction=200, seed=0)
    index.build()
    exact = ExactSIMD(ds.vectors)
    all_ids = np.arange(ds.n, dtype=np.int32)
    recalls = []
    for q in ds.queries:
        truth, _, _ = exact.search(q, all_ids, k=10)
        pred, _, _ = index.search(q, ef=100, k=10)
        recalls.append(recall_at_k(pred, truth, 10))
    mean_recall = float(np.mean(recalls))
    assert 0.95 <= mean_recall <= 0.99


def test_v2_baseline_still_constructs(small_index):
    method = CostBoundedAdaptiveHNSW(small_index, use_ema=False, ef_search=32)
    assert method.name == "CostBoundedAdaptiveHNSW"
    assert method.use_teleport is False
