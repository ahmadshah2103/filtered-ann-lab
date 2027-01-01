"""Shared fixtures: small clustered datasets and a built HNSW graph."""

from __future__ import annotations

import pytest

from filtered_ann_lab.index.hnsw import HNSWIndex
from filtered_ann_lab.workloads.vectors import generate_clustered_dataset


@pytest.fixture(scope="session")
def small_dataset():
    return generate_clustered_dataset(
        n_vectors=800, dim=32, n_queries=12, n_clusters=16, seed=7
    )


@pytest.fixture(scope="session")
def small_index(small_dataset):
    index = HNSWIndex(small_dataset.vectors, m=8, ef_construction=64, seed=7)
    index.build()
    return index


@pytest.fixture(scope="session")
def recall_dataset():
    return generate_clustered_dataset(
        n_vectors=4000, dim=384, n_queries=40, n_clusters=32, seed=3
    )


@pytest.fixture(scope="session")
def recall_index(recall_dataset):
    index = HNSWIndex(recall_dataset.vectors, m=16, ef_construction=200, seed=3)
    index.build()
    return index
