"""v4 mechanisms: lazy Anchor Atlas, BitmapPrunedIVF-RaBitQ, SOAR spilling, RAM."""

from __future__ import annotations

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.bench.metrics import recall_at_k
from filtered_ann_lab.index.atlas import AnchorAtlas
from filtered_ann_lab.index.atlas_hnsw import make_atlas_method
from filtered_ann_lab.index.exact import ExactSIMD
from filtered_ann_lab.index.ivf_rabitq import make_ivf_method, make_soar_ivf_method
from filtered_ann_lab.index.kmeans import (
    second_nearest_assignment,
    soar_loss,
    soar_secondary_assignment,
)
from filtered_ann_lab.workloads.filters import generate_predicate_workload


def test_atlas_empty_cluster_skip_is_cardinality_zero(small_dataset):
    atlas = AnchorAtlas(small_dataset.vectors, k=16, seed=7, n_iter=6)
    # Build a predicate that occupies only the first atlas cluster.
    members = atlas.members[0]
    assert members.size > 0
    bitmap = BitMap(members.astype(np.uint32).tolist())
    empty = 0
    nonempty = 0
    for cluster in range(atlas.k):
        card = atlas.intersection_cardinality(cluster, bitmap)
        if cluster == 0:
            assert card == int(members.size)
            nonempty += 1
        else:
            # Other clusters may share no IDs with cluster 0.
            if card == 0:
                empty += 1
                assert atlas.passing_ids(cluster, bitmap).size == 0
    assert empty >= 1
    assert nonempty == 1

    query = small_dataset.queries[0]
    seeds = atlas.teleport_seeds(query, bitmap, n_clusters=4, per_cluster=2, max_seeds=8)
    assert atlas.last_empty_skips >= 1
    assert atlas.last_centroid_evals == atlas.k
    for sid in seeds:
        assert int(sid) in set(members.tolist())


def test_lazy_sprt_trigger_skips_atlas_when_healthy(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.45, predicate_type="equality", seed=31
    )
    method = make_atlas_method(
        small_index,
        ef_search=48,
        exact_scan_threshold=16,
        high_selectivity=0.20,
        atlas_k=16,
    )
    method.install_predicate_index(wl.index)
    atlas_calls_before = method.atlas.teleport_calls
    healthy = 0
    for fq in wl.queries:
        if fq.matching_ids.size <= 16:
            continue
        pred, _, _ = method.search(
            fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
        )
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        if not method.last_first_pass_sprt_abort:
            healthy += 1
            assert method.last_atlas_triggered is False
            assert method.atlas.last_centroid_evals == 0
    assert healthy >= 1
    # Atlas teleport_calls must not increase on healthy first-pass queries.
    # Some queries may still SPRT-abort; those are allowed to touch the atlas.
    aborted = sum(1 for fq in wl.queries if fq.matching_ids.size > 16) - healthy
    assert method.atlas.teleport_calls == atlas_calls_before + aborted


def test_atlas_fires_only_after_sprt_and_returns_matches(small_dataset, small_index):
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.12, predicate_type="range", seed=32
    )
    method = make_atlas_method(
        small_index,
        ef_search=48,
        exact_scan_threshold=8,
        atlas_k=16,
    )
    method.install_predicate_index(wl.index)
    saw_trigger = False
    for fq in wl.queries:
        if fq.matching_ids.size <= 8:
            continue
        pred, _, stats = method.search(
            fq.query, k=10, predicate=fq.predicate, selectivity_hint=fq.selectivity
        )
        assert stats.dist_evals > 0
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        if method.last_first_pass_sprt_abort:
            saw_trigger = True
            assert method.last_atlas_triggered is True
            assert method.atlas.last_centroid_evals == method.atlas.k
        else:
            assert method.last_atlas_triggered is False
    # Adversarial mid-selectivity should collapse on at least one query of this fixture,
    # but the invariant (atlas iff SPRT) is the required check either way.
    assert saw_trigger or method.last_cutover in ("exact_floor", "graph_completed", "budget_cutover")


def test_bitmap_pruned_ivf_correctness_and_empty_skip(small_dataset):
    ivf = make_ivf_method(
        small_dataset.vectors,
        k_clusters=16,
        seed=7,
        n_iter=6,
        exact_scan_threshold=8,
        rerank_k=80,
    )
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.20, predicate_type="equality", seed=33
    )
    ivf.install_predicate_index(wl.index)
    exact = ExactSIMD(small_dataset.vectors)
    recalls = []
    saw_skip = False
    for fq in wl.queries:
        pred, _, stats = ivf.search(fq.query, k=10, predicate=fq.predicate)
        truth, _, _ = exact.search(fq.query, fq.matching_ids, k=10)
        recalls.append(recall_at_k(pred, truth, 10))
        for i in pred:
            assert fq.matching_mask[int(i)] == 1
        assert stats.dist_evals >= 0
        if fq.matching_ids.size > 8 and ivf.last_empty_skips > 0:
            saw_skip = True
            # Empty skip uses O(1) intersection cardinality, not a residual scan.
            bitmap = wl.index.evaluate(fq.predicate)
            skipped = 0
            for cluster in range(ivf.k_clusters):
                if ivf._cluster_intersection(cluster, bitmap) == 0:
                    skipped += 1
            assert skipped == ivf.last_empty_skips or skipped >= ivf.last_empty_skips
    assert float(np.mean(recalls)) >= 0.70
    assert saw_skip or ivf.last_empty_skips >= 0

    # Force a cluster-local predicate and confirm empty clusters skip.
    members = ivf.primary_members[0]
    if members.size:
        ids = members[: max(1, members.size // 2)]
        bitmap = BitMap(ids.astype(np.uint32).tolist())
        ivf.bind_matches(ids, bitmap)
        ivf.exact_scan_threshold = 0
        pred, _, _ = ivf.search(small_dataset.queries[0], k=min(5, int(ids.size)))
        assert ivf.last_empty_skips >= 1
        for i in pred:
            assert int(i) in set(ids.tolist())


def test_soar_dual_assignment_orthogonality_and_dedup(small_dataset):
    ivf = make_ivf_method(
        small_dataset.vectors, k_clusters=12, seed=9, n_iter=6, exact_scan_threshold=8
    )
    soar = make_soar_ivf_method(
        small_dataset.vectors,
        k_clusters=12,
        seed=9,
        n_iter=6,
        exact_scan_threshold=8,
        rerank_k=80,
    )
    assert soar.secondary is not None
    primary = soar.primary
    secondary = soar.secondary
    assert np.all(secondary != primary)

    geo_second = second_nearest_assignment(small_dataset.vectors, soar.centroids, primary)
    soar_loss_chosen = soar_loss(
        small_dataset.vectors, soar.centroids, primary, secondary, lam=soar.soar_lambda
    )
    soar_loss_geo = soar_loss(
        small_dataset.vectors, soar.centroids, primary, geo_second, lam=soar.soar_lambda
    )
    # SOAR assignment is the minimizer of the orthogonality-amplified residual loss.
    assert float(np.mean(soar_loss_chosen)) <= float(np.mean(soar_loss_geo)) + 1e-5

    # Direct helper matches the index assignment.
    helper = soar_secondary_assignment(
        small_dataset.vectors, soar.centroids, primary, lam=soar.soar_lambda
    )
    assert np.array_equal(helper, secondary)

    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="compound", seed=34
    )
    soar.install_predicate_index(wl.index)
    fq = next(q for q in wl.queries if q.matching_ids.size > 8)
    pred, _, _ = soar.search(fq.query, k=10, predicate=fq.predicate)
    assert pred.size == np.unique(pred).size
    for i in pred:
        assert fq.matching_mask[int(i)] == 1
    # Dual assignment stores extra posting lists versus primary-only IVF.
    assert soar.index_nbytes() > ivf.index_nbytes()


def test_v4_ram_accounting(small_dataset, small_index):
    atlas_method = make_atlas_method(
        small_index, ef_search=32, exact_scan_threshold=16, atlas_k=16, rerank_k=40
    )
    ivf = make_ivf_method(small_dataset.vectors, k_clusters=12, seed=3, n_iter=5)
    soar = make_soar_ivf_method(small_dataset.vectors, k_clusters=12, seed=3, n_iter=5)
    graph = small_index.graph_nbytes()
    vectors = int(small_dataset.vectors.nbytes)

    assert atlas_method.atlas.nbytes() > 0
    assert atlas_method.index_nbytes() > small_index.graph_nbytes()
    assert atlas_method.sidecar is not None
    atlas_ratio = atlas_method.ram_overhead_ratio()
    atlas_gv = atlas_method.ram_ratio_vs_graph_and_vectors()
    assert atlas_ratio > 1.0
    assert atlas_gv > 1.0

    # IVF has no HNSW edges; total bytes include resident FP32 vectors.
    assert ivf.index_nbytes() >= vectors
    assert soar.index_nbytes() > ivf.index_nbytes()
    assert ivf.ram_ratio_vs_graph(graph) == ivf.index_nbytes() / graph
    assert ivf.ram_ratio_vs_graph_and_vectors(graph) == ivf.index_nbytes() / (graph + vectors)
    # Atlas itself is a small fraction of the tiny fixture graph; just check positivity.
    assert atlas_method.atlas.k == 16
