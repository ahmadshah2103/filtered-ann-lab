"""Selectivity sweep and three filter-vector correlation regimes."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from pyroaring import BitMap

from filtered_ann_lab.workloads.vectors import ClusteredDataset

SELECTIVITIES: tuple[float, ...] = (0.0005, 0.001, 0.005, 0.01, 0.05, 0.10, 0.25, 0.50)
CORRELATION_REGIMES: tuple[str, ...] = ("uncorrelated", "positive", "adversarial")


@dataclass
class FilterQuery:
    query: np.ndarray
    authorized_ids: np.ndarray
    authorized_mask: np.ndarray
    selectivity: float
    regime: str
    query_cluster: int


@dataclass
class FilterWorkload:
    dataset: ClusteredDataset
    regime: str
    selectivity: float
    queries: list[FilterQuery]


def _ids_to_mask(n: int, ids: np.ndarray) -> np.ndarray:
    mask = np.zeros(n, dtype=np.uint8)
    if ids.size:
        mask[ids] = 1
    return mask


def _target_count(n: int, selectivity: float) -> int:
    return max(1, min(n, int(round(n * selectivity))))


def _cluster_order_by_distance(centers: np.ndarray, query_cluster: int) -> np.ndarray:
    c = centers[query_cluster]
    d2 = np.sum((centers - c) ** 2, axis=1)
    return np.argsort(d2, kind="mergesort")


def _take_from_clusters(
    labels: np.ndarray,
    cluster_ids: np.ndarray,
    k: int,
    rng: np.random.Generator,
) -> np.ndarray:
    pools = [np.flatnonzero(labels == int(c)) for c in cluster_ids]
    chosen: list[np.ndarray] = []
    have = 0
    for pool in pools:
        if have >= k:
            break
        if pool.size == 0:
            continue
        need = k - have
        if pool.size <= need:
            chosen.append(pool)
            have += int(pool.size)
        else:
            pick = rng.choice(pool, size=need, replace=False)
            chosen.append(pick)
            have += need
    if not chosen:
        return np.empty(0, dtype=np.int32)
    ids = np.concatenate(chosen).astype(np.int32)
    if ids.size > k:
        ids = rng.choice(ids, size=k, replace=False).astype(np.int32)
    return ids


def generate_filter_workload(
    dataset: ClusteredDataset,
    regime: str,
    selectivity: float,
    seed: int = 0,
) -> FilterWorkload:
    if regime not in CORRELATION_REGIMES:
        raise ValueError(f"unknown regime {regime}")
    rng = np.random.default_rng(seed + 17 * (CORRELATION_REGIMES.index(regime) + 1))
    n = dataset.n
    k = _target_count(n, selectivity)
    queries: list[FilterQuery] = []

    global_ids: np.ndarray | None = None
    if regime == "uncorrelated":
        global_ids = rng.choice(n, size=k, replace=False).astype(np.int32)

    far_half = max(1, dataset.n_clusters // 2)

    for qi in range(dataset.queries.shape[0]):
        q = dataset.queries[qi]
        qc = int(dataset.query_labels[qi])
        if regime == "uncorrelated":
            ids = global_ids if global_ids is not None else np.empty(0, dtype=np.int32)
        elif regime == "positive":
            order = _cluster_order_by_distance(dataset.centers, qc)
            ids = _take_from_clusters(dataset.labels, order, k, rng)
        else:
            order = _cluster_order_by_distance(dataset.centers, qc)
            distant = order[-far_half:]
            ids = _take_from_clusters(dataset.labels, distant, k, rng)
            if ids.size < k:
                # Fill from the globally farthest clusters if a distant pool is thin.
                ids = _take_from_clusters(dataset.labels, order[::-1], k, rng)
        mask = _ids_to_mask(n, ids)
        queries.append(
            FilterQuery(
                query=q,
                authorized_ids=ids,
                authorized_mask=mask,
                selectivity=float(ids.size) / float(n),
                regime=regime,
                query_cluster=qc,
            )
        )
    return FilterWorkload(dataset=dataset, regime=regime, selectivity=selectivity, queries=queries)


def bitmap_from_ids(ids: np.ndarray) -> BitMap:
    return BitMap(np.asarray(ids, dtype=np.uint32).tolist())


def mean_authorized_cluster_distance(
    dataset: ClusteredDataset, fq: FilterQuery
) -> tuple[float, float]:
    """Return (mean cluster-center distance of authorized vectors, of all vectors)."""
    c = dataset.centers[fq.query_cluster]
    auth_labels = dataset.labels[fq.authorized_ids]
    auth_d = np.linalg.norm(dataset.centers[auth_labels] - c, axis=1).mean()
    all_d = np.linalg.norm(dataset.centers[dataset.labels] - c, axis=1).mean()
    return float(auth_d), float(all_d)
