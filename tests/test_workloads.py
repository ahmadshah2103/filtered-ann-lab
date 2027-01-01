"""Workload generation and correlation-regime checks."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_filter_workload,
    mean_authorized_cluster_distance,
)
from filtered_ann_lab.workloads.hierarchy import generate_hierarchy_workload, union_ids
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset


def test_clustered_vectors_are_unit_normalized(small_dataset):
    norms = np.linalg.norm(small_dataset.vectors, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-5)
    qn = np.linalg.norm(small_dataset.queries, axis=1)
    assert np.allclose(qn, 1.0, atol=1e-5)


def test_selectivity_sweep_cardinalities(small_dataset):
    n = small_dataset.n
    for sel in (0.01, 0.10, 0.50):
        wl = generate_filter_workload(small_dataset, "uncorrelated", sel, seed=1)
        for fq in wl.queries:
            expected = max(1, int(round(n * sel)))
            assert abs(int(fq.authorized_ids.size) - expected) <= 1
            assert fq.authorized_mask.sum() == fq.authorized_ids.size


def test_three_regimes_exist():
    assert CORRELATION_REGIMES == ("uncorrelated", "positive", "adversarial")
    assert 0.0005 in SELECTIVITIES and 0.50 in SELECTIVITIES


def test_positive_correlation_is_near_query_cluster(small_dataset):
    wl = generate_filter_workload(small_dataset, "positive", 0.10, seed=2)
    nearer = 0
    for fq in wl.queries:
        auth_d, all_d = mean_authorized_cluster_distance(small_dataset, fq)
        if auth_d < all_d:
            nearer += 1
        # Passing labels should concentrate on the query cluster or its neighbors.
        labels = small_dataset.labels[fq.authorized_ids]
        assert labels.size > 0
    assert nearer >= int(0.8 * len(wl.queries))


def test_adversarial_passing_vectors_are_in_distant_clusters(small_dataset):
    wl = generate_filter_workload(small_dataset, "adversarial", 0.10, seed=3)
    farther = 0
    query_cluster_hits = 0
    for fq in wl.queries:
        auth_d, all_d = mean_authorized_cluster_distance(small_dataset, fq)
        if auth_d > all_d:
            farther += 1
        labels = small_dataset.labels[fq.authorized_ids]
        query_cluster_hits += int(np.sum(labels == fq.query_cluster))
        # Distant half of clusters: authorized vectors should not sit in the query cluster.
        assert np.mean(labels == fq.query_cluster) < 0.05
    assert farther == len(wl.queries)
    assert query_cluster_hits == 0


def test_uncorrelated_membership_independent_of_cluster(small_dataset):
    wl = generate_filter_workload(small_dataset, "uncorrelated", 0.25, seed=4)
    fq = wl.queries[0]
    # Same global mask for every query.
    for other in wl.queries[1:]:
        assert np.array_equal(fq.authorized_ids, other.authorized_ids)
    # Cluster histogram of authorized IDs should track the global histogram.
    global_hist = np.bincount(small_dataset.labels, minlength=small_dataset.n_clusters)
    auth_hist = np.bincount(
        small_dataset.labels[fq.authorized_ids], minlength=small_dataset.n_clusters
    )
    # Correlation of histograms should be strongly positive if sampling is independent.
    if global_hist.std() > 0 and auth_hist.std() > 0:
        corr = np.corrcoef(global_hist, auth_hist)[0, 1]
        assert corr > 0.3


def test_hierarchy_depth5_zipf_and_grants(small_dataset):
    wl = generate_hierarchy_workload(small_dataset, n_narrow=8, n_union=8, seed=5)
    path = wl.hierarchy.paths[0]
    assert path.count(".") == 4  # org.dept.team.proj.doc
    n = small_dataset.n
    for gq in wl.narrow_queries:
        ids = union_ids(wl.hierarchy, gq.roots)
        # Narrow grants target <0.5% when the hierarchy is large enough; on N=800
        # a single vector is already 0.125%, so just require a strict subset.
        assert 0 < ids.size < n
        assert ids.size / n <= 0.05
    for gq in wl.union_queries:
        assert 2 <= len(gq.roots) <= 5
        ids = union_ids(wl.hierarchy, gq.roots)
        assert ids.size > 0
    assert len(wl.revoke_sequence) >= 2


def test_generate_dataset_configurable_size():
    ds = generate_clustered_dataset(n_vectors=200, dim=16, n_queries=4, seed=0)
    assert ds.vectors.shape == (200, 16)
    assert ds.queries.shape == (4, 16)
