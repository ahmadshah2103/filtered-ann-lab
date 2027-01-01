"""General predicate workload generation and correlation-regime checks."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.workloads.filters import (
    CORRELATION_REGIMES,
    SELECTIVITIES,
    generate_predicate_workload,
    mean_matching_cluster_distance,
)
from filtered_ann_lab.workloads.predicates import (
    PREDICATE_TYPES,
    And,
    Eq,
    Or,
    PredicateIndex,
    Range,
)
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset


def test_clustered_vectors_are_unit_normalized(small_dataset):
    norms = np.linalg.norm(small_dataset.vectors, axis=1)
    assert np.allclose(norms, 1.0, atol=1e-5)
    qn = np.linalg.norm(small_dataset.queries, axis=1)
    assert np.allclose(qn, 1.0, atol=1e-5)


def test_three_regimes_and_predicate_types_exist():
    assert CORRELATION_REGIMES == ("uncorrelated", "positive", "adversarial")
    assert PREDICATE_TYPES == ("equality", "range", "compound")
    assert 0.0005 in SELECTIVITIES and 0.50 in SELECTIVITIES


def test_predicate_index_matches_bruteforce(small_dataset):
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.10, predicate_type="compound", seed=1
    )
    fq = wl.queries[0]
    brute = []
    attrs = wl.attrs
    pred = fq.predicate
    assert isinstance(pred, Or)
    assert isinstance(pred.left, And)
    assert isinstance(pred.left.left, Eq)
    cats = set(pred.left.left.values)
    price = pred.left.right
    ts = pred.right
    assert isinstance(price, Range) and isinstance(ts, Range)
    for i in range(small_dataset.n):
        left = int(attrs.category[i]) in cats and price.lo <= attrs.price[i] <= price.hi
        right = ts.lo <= attrs.timestamp[i] <= ts.hi
        if left or right:
            brute.append(i)
    assert set(fq.matching_ids.tolist()) == set(brute)
    # Re-evaluate through a fresh index.
    pindex = PredicateIndex(attrs)
    assert set(pindex.matching_ids(pred).tolist()) == set(brute)


def test_high_cardinality_categories(small_dataset):
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.10, predicate_type="equality", seed=2
    )
    assert wl.attrs.n_categories >= 32
    assert int(wl.attrs.category.max()) < wl.attrs.n_categories


def test_selectivity_is_in_a_reasonable_band(small_dataset):
    n = small_dataset.n
    for ptype in PREDICATE_TYPES:
        wl = generate_predicate_workload(
            small_dataset, "uncorrelated", 0.10, predicate_type=ptype, seed=3
        )
        for fq in wl.queries:
            assert fq.matching_ids.size > 0
            assert fq.matching_mask.sum() == fq.matching_ids.size
            # Predicate construction targets ~10%; allow a wide band because
            # category unions and BETWEEN windows are discrete.
            assert 0.01 <= fq.matching_ids.size / n <= 0.45


def test_positive_correlation_is_near_query_cluster(small_dataset):
    wl = generate_predicate_workload(
        small_dataset, "positive", 0.10, predicate_type="equality", seed=4
    )
    nearer = 0
    for fq in wl.queries:
        if fq.matching_ids.size == 0:
            continue
        match_d, all_d = mean_matching_cluster_distance(small_dataset, fq)
        if match_d < all_d:
            nearer += 1
    assert nearer >= int(0.6 * len(wl.queries))


def test_adversarial_matching_vectors_are_in_distant_clusters(small_dataset):
    wl = generate_predicate_workload(
        small_dataset, "adversarial", 0.10, predicate_type="range", seed=5
    )
    farther = 0
    for fq in wl.queries:
        if fq.matching_ids.size == 0:
            continue
        match_d, all_d = mean_matching_cluster_distance(small_dataset, fq)
        if match_d > all_d:
            farther += 1
        labels = small_dataset.labels[fq.matching_ids]
        # Matching mass should not concentrate on the query cluster.
        assert np.mean(labels == fq.query_cluster) < 0.35
    assert farther >= int(0.7 * len(wl.queries))


def test_uncorrelated_membership_independent_of_cluster(small_dataset):
    wl = generate_predicate_workload(
        small_dataset, "uncorrelated", 0.25, predicate_type="equality", seed=6
    )
    fq = wl.queries[0]
    global_hist = np.bincount(small_dataset.labels, minlength=small_dataset.n_clusters)
    match_hist = np.bincount(
        small_dataset.labels[fq.matching_ids], minlength=small_dataset.n_clusters
    )
    if global_hist.std() > 0 and match_hist.std() > 0:
        corr = np.corrcoef(global_hist, match_hist)[0, 1]
        assert corr > 0.2


def test_range_and_compound_predicates_evaluate(small_dataset):
    for ptype in ("range", "compound"):
        wl = generate_predicate_workload(
            small_dataset, "positive", 0.15, predicate_type=ptype, seed=7
        )
        fq = wl.queries[0]
        ids = wl.index.matching_ids(fq.predicate)
        assert np.array_equal(np.sort(ids), np.sort(fq.matching_ids))


def test_generate_dataset_configurable_size():
    ds = generate_clustered_dataset(n_vectors=200, dim=16, n_queries=4, seed=0)
    assert ds.vectors.shape == (200, 16)
    assert ds.queries.shape == (4, 16)
