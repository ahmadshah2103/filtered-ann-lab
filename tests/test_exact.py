"""ExactSIMD ground-truth accuracy."""

from __future__ import annotations

import numpy as np

from filtered_ann_lab.index.exact import ExactSIMD


def _brute(vectors, query, ids, k):
    sub = vectors[ids]
    d = np.sum((sub - query) ** 2, axis=1)
    order = np.argsort(d, kind="mergesort")[:k]
    return ids[order], d[order]


def test_exact_simd_matches_bruteforce(small_dataset):
    exact = ExactSIMD(small_dataset.vectors)
    rng = np.random.default_rng(0)
    ids = rng.choice(small_dataset.n, size=120, replace=False).astype(np.int32)
    q = small_dataset.queries[0]
    pred, dist, stats = exact.search(q, ids, k=10)
    truth, td = _brute(small_dataset.vectors, q, ids, 10)
    assert np.array_equal(pred, truth)
    assert np.allclose(dist, td, atol=1e-5)
    assert stats.dist_evals == ids.size


def test_exact_simd_empty_authorized(small_dataset):
    exact = ExactSIMD(small_dataset.vectors)
    pred, dist, stats = exact.search(small_dataset.queries[0], np.empty(0, dtype=np.int32), k=10)
    assert pred.size == 0
    assert dist.size == 0
    assert stats.dist_evals == 0


def test_exact_simd_k_larger_than_authorized(small_dataset):
    exact = ExactSIMD(small_dataset.vectors)
    ids = np.array([1, 5, 9], dtype=np.int32)
    pred, _, _ = exact.search(small_dataset.queries[1], ids, k=10)
    assert pred.size == 3
    assert set(pred.tolist()) == set(ids.tolist())
